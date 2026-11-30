"""Exclusive content-addressed source/state/code and complete-law issue custody."""
import copy,json,shutil,os,uuid
from pathlib import Path
import numpy as np
from .forecast_bootstrap import ROOT,RUN,OPS,sha,emit,now

def archive(snapshot_path,snapshot,forward):
    from .forecast_engine.pipeline import pieces
    from .forecast_engine.native_core import PipelineFailure
    home=forward/'issue-archives'/(snapshot['decision_date']+'-0910');home.mkdir(parents=True,exist_ok=True)
    objects=forward/'archive-objects';objects.mkdir(parents=True,exist_ok=True)
    prepared=json.loads((ROOT/snapshot['preparation']['file']).read_text());sources={}
    for row in snapshot['sources']+prepared['receipts']+prepared['code_sources']+[snapshot['official_calendar'],snapshot['preparation']]:sources[row['file']]=row['sha256']
    sources[Path(snapshot_path).relative_to(ROOT).as_posix()]=sha(snapshot_path)
    for row in snapshot['forecasts']:
        sources[row['file']]=row['sha256'];sources[row['replay']['file']]=row['replay']['sha256']
    # Retain actual dated feature matrices and fitted states as well as their
    # receipt summaries; mutable shared work files cannot erase this issue.
    for directory in [OPS/f"pipeline/preparations/{snapshot['decision_date']}",OPS/f"pipeline/weekly/preparations/{snapshot['decision_date']}",OPS/f"risk/{snapshot['decision_date']}",OPS/f"acquisition/{snapshot['decision_date']}"]:
        for p in directory.rglob('*'):
            if p.is_file():sources[p.relative_to(ROOT).as_posix()]=sha(p)
    members=[]
    for original,digest in sorted(sources.items()):
        p=ROOT/original
        if not p.is_file() or sha(p)!=digest:raise PipelineFailure('BLOCKED BY DATA','Issuearchiveinputchanged:'+original)
        dest=objects/digest
        if not dest.exists():
            pending=home/'pending';pending.mkdir(exist_ok=True);temporary=pending/uuid.uuid4().hex
            with p.open('rb') as a,temporary.open('xb') as b:shutil.copyfileobj(a,b,1024*1024)
            if sha(temporary)!=digest:raise PipelineFailure('BLOCKED BY DATA','Issuearchivecopychangedwhiletransferring')
            try:os.link(temporary,dest) # atomic exclusive publication; never replaces a prior object
            except FileExistsError:pass
            temporary.unlink()
        if sha(dest)!=digest:raise PipelineFailure('BLOCKED BY DATA','Issuearchiveobjectchecksumfailure')
        members.append(dict(original_file=original,sha256=digest,archived_object=dest.relative_to(ROOT).as_posix(),bytes=p.stat().st_size))
    laws=[pieces(ROOT/r['file'])[r['law_index']] for r in snapshot['forecasts']];size=np.array([len(l.atoms) for l in laws],np.int64)
    arrays=dict(atoms=np.concatenate([l.atoms for l in laws]),weights=np.concatenate([l.weights for l in laws]),offsets=np.r_[0,np.cumsum(size)])
    book=home/'complete-laws.npz'
    if book.exists():
        with np.load(book) as z:
            for k,v in arrays.items():
                if not np.array_equal(z[k],v):raise PipelineFailure('BLOCKED BY REPLAY','Differentcomplete-lawsalreadyarchivedforthisissue')
    else:
        with book.open('xb') as output:np.savez_compressed(output,**arrays)
    manifest=home/'manifest.json';value=dict(archived_at_utc=now(),source_snapshot_sha256=sha(snapshot_path),source_snapshot_file=Path(snapshot_path).relative_to(ROOT).as_posix(),complete_law_file=book.relative_to(ROOT).as_posix(),complete_law_sha256=sha(book),members=members,models=[dict(model=r['model'],horizon=r['horizon'],law_index=i,original_law=dict(file=r['file'],sha256=r['sha256'],law_index=r['law_index'])) for i,r in enumerate(snapshot['forecasts'])],meaning='Anarchivebecomesagenuineissueonlywhenitsseparatereal-clock-guardedimmutableissuerecordexists;orphanedpreparationsarenotforecasts.',orders=0)
    if manifest.exists():
        old=json.loads(manifest.read_text())
        if old['source_snapshot_sha256']!=value['source_snapshot_sha256']:raise PipelineFailure('BLOCKED BY REPLAY','Differentstagedsnapshotalreadyarchivedforthisissue')
    else:
        with manifest.open('x',encoding='utf-8') as output:json.dump(value,output,indent=2)
    result=copy.deepcopy(snapshot)
    for i,r in enumerate(result['forecasts']):
        r['source_law']=dict(file=r['file'],sha256=r['sha256'],law_index=r['law_index']);r.update(file=book.relative_to(ROOT).as_posix(),sha256=sha(book),law_index=i)
    result['immutable_archive']=dict(file=manifest.relative_to(ROOT).as_posix(),sha256=sha(manifest));return result
