"""Copy pinned operational implementation/state into a V26-owned namespace."""
from pathlib import Path
import json,hashlib,shutil,datetime,ast,os

ROOT=Path(__file__).resolve().parents[2]
SRC=Path(__file__).parent
SEALED=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001'
RUNTIME=ROOT/'artifacts/nifty_forecast_v26/forward_runtime'
_override=os.environ.get('NIFTY_V26_OPERATIONAL_RUN')
if _override and not Path(_override).resolve().is_relative_to(RUNTIME.resolve()):raise ValueError('Operationaloutputoverridemuststayinsideseparateforward_runtime')
RUN=Path(_override).resolve() if _override else SEALED
OPS=RUN/'operations'
V25=ROOT/'artifacts/nifty_forecast_v25/2026-11-26/run-001'
LEGACY=ROOT/'research/nifty_forecast_v25'

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def emit(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf-8')

def transport_body(body):
    body=body.replace("ctx=Decision.make(s['decision_date'],21,", "ctx=Decision.make(s['decision_date'],max((x.get('horizon',21) for x in s.get('forecasts',[])),default=21),")
    body=body.replace('    return out\n\ndef status(ctx):',"    valid={}\n    for key,item in out.items():\n        try:Decision.make(ctx.day,key[1])\n        except PipelineFailure:continue\n        valid[key]=item\n    return valid\n\ndef status(ctx):")
    return body

def routing_body(body):
    body=body.replace('import json,hashlib,datetime as dt','import json,hashlib,datetime as dt,os')
    body=body.replace("OUT=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001/operations'", "_runtime=os.environ.get('NIFTY_V26_OPERATIONAL_RUN')\nif _runtime and not Path(_runtime).resolve().is_relative_to((ROOT/'artifacts/nifty_forecast_v26/forward_runtime').resolve()):raise ValueError('Invalidoperationalruntimeroot')\nOUT=(Path(_runtime).resolve() if _runtime else ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001')/'operations'")
    return body

def runtime_bootstrap():
    """Copy state/certs once; future scheduled execution never rewrites code or sealed run."""
    frozen=json.loads((SEALED/'operations/bootstrap.json').read_text())
    for r in frozen['source_copies']:
        assert sha(ROOT/r['original'])==r['original_sha256'];assert sha(ROOT/r['copy'])==r['copy_sha256']
    receipt=OPS/'bootstrap.json'
    if receipt.exists():return json.loads(receipt.read_text())
    seeded=[]
    for relative in ['pipeline','risk/replay.json','risk/replay-cases.csv']:
        source=SEALED/'operations'/relative
        files=sorted(p for p in source.rglob('*') if p.is_file()) if source.is_dir() else [source]
        for p in files:
            rel=p.relative_to(SEALED/'operations')
            if len(rel.parts)>1 and rel.parts[1] in ['staged','status','verification']:continue
            target=OPS/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
            seeded.append(dict(source=p.relative_to(ROOT).as_posix(),target=target.relative_to(ROOT).as_posix(),sha256=sha(p)))
    rec=dict(created_at_utc=now(),classification='Mutableoperationalruntime,separatefromsealedNov26research',sealed_bootstrap_sha256=sha(SEALED/'operations/bootstrap.json'),source_copies=frozen['source_copies'],seeded_files=seeded,immutable_code=True,orders=0)
    emit(receipt,rec);return rec

def bootstrap():
    if RUN!=SEALED:return runtime_bootstrap()
    dest=SRC/'forecast_engine';dest.mkdir(parents=True,exist_ok=True)
    receipt=OPS/'bootstrap.json'
    if receipt.exists():
        rec=json.loads(receipt.read_text())
        for row in rec['source_copies']:
            assert sha(ROOT/row['original'])==row['original_sha256']
            assert sha(ROOT/row['copy'])==row['copy_sha256']
        if not rec.get('per_horizon_transport'):
            history=OPS/'transport-amendment';history.mkdir(exist_ok=True)
            shutil.copy2(receipt,history/'bootstrap-before.json');target=dest/'pipeline.py';shutil.copy2(target,history/'pipeline-before.py')
            body=transport_body(target.read_text());ast.parse(body);target.write_text(body,encoding='utf-8')
            row=next(x for x in rec['source_copies'] if x['copy'].endswith('/pipeline.py'));row['copy_sha256']=sha(target);row['edits'].append('V26transportvalidateslargestactuallyissuedhorizonandfiltersunauthorized2027targetmodelsindividually;nomathchanges')
            rec['per_horizon_transport']=True;rec['transport_amended_at_utc']=now();emit(receipt,rec)
        if not rec.get('separate_forward_runtime'):
            history=OPS/'runtime-routing-amendment';history.mkdir(exist_ok=True);shutil.copy2(receipt,history/'bootstrap-before.json');target=dest/'common.py';shutil.copy2(target,history/'common-before.py')
            body=routing_body(target.read_text());ast.parse(body);target.write_text(body,encoding='utf-8')
            row=next(x for x in rec['source_copies'] if x['copy'].endswith('/common.py'));row['copy_sha256']=sha(target);row['edits'].append('Dedicatedforward_runtimeoutputoverride;futureschedulerwritesnoresearchartifactorcode')
            rec['separate_forward_runtime']=True;rec['runtime_routing_amended_at_utc']=now();emit(receipt,rec)
        return rec
    selected=sorted(LEGACY.glob('native*.py'))+[LEGACY/'pipeline.py',LEGACY/'laws.py',LEGACY/'common.py']
    # native_v25 imports statistical writers and is deliberately not a
    # production candidate; the V25 VAR needs its own production replay first.
    selected=[p for p in selected if p.name!='native_v25.py']
    copies=[]
    for p in selected:
        body=p.read_text(encoding='utf-8')
        edits=[]
        if p.name=='common.py':
            body=body.replace('parents[2]','parents[3]').replace("OUT=ROOT/'artifacts/nifty_forecast_v25/2026-11-26/run-001'","OUT=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001/operations'")
            body=routing_body(body)
            edits=['ROOT parent depth adjusted for forecast_engine namespace','Output root changed to V26 operations; all old sources remain read-only']
        if p.name=='pipeline.py':
            body=transport_body(body);edits=['V26per-horizontransportrejects2027modelswithoutblockingauthorizedweeklymodels;nomathematicalchanges']
        ast.parse(body);target=dest/p.name;target.write_text(body,encoding='utf-8')
        copies.append(dict(original=p.relative_to(ROOT).as_posix(),original_sha256=sha(p),copy=target.relative_to(ROOT).as_posix(),copy_sha256=sha(target),edits=edits))
    (dest/'__init__.py').write_text('"""Pinned forecast-only implementation owned by V26."""\n',encoding='utf-8')
    seed=V25/'pipeline';out=OPS/'pipeline';seeded=[]
    for p in sorted(seed.rglob('*')):
        if not p.is_file():continue
        relative=p.relative_to(seed)
        if relative.parts[0] in ['staged','status','verification'] or p.name=='completion.json':continue
        target=out/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
        seeded.append(dict(source=p.relative_to(ROOT).as_posix(),target=target.relative_to(ROOT).as_posix(),sha256=sha(p)))
    rec=dict(created_at_utc=now(),meaning='Operational-only copied implementation and cached source/state/replay evidence. No predecessor writer invoked; seeded laws remain late reconstructions, not issues.',source_copies=copies,seeded_files=seeded,orders=0,per_horizon_transport=True,separate_forward_runtime=True)
    emit(receipt,rec);return rec

if __name__=='__main__':
    r=bootstrap();print('V26 forecast-only namespace ready:',len(r['source_copies']),'modules;',len(r['seeded_files']),'cached artifacts;0issues')
