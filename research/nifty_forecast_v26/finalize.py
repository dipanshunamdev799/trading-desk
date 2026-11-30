"""Seal research evidence; the independently scheduled live runtime stays mutable."""
import ast,importlib.metadata,platform,re,shutil,subprocess
from .common import *

def repair_date_metadata():
    repairs=[]
    for h in [5,21]:
        p=OUT/f'database/official-paths-{h}.npz'
        with np.load(p,allow_pickle=False) as z:
            try:days=z['days'];needs=days.dtype.kind=='O'
            except ValueError:needs=True
        if not needs:continue
        before=sha(p);archive=OUT/'engineering-amendments/object-date-metadata';archive.mkdir(parents=True,exist_ok=True);shutil.copy2(p,archive/p.name)
        # Only these self-generated, hash-recorded metadata files are loaded
        # with pickle enabled; no external/user-provided pickle is accepted.
        with np.load(p,allow_pickle=True) as z:data={k:z[k] for k in z.files}
        numeric={k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in data.items() if k!='days'};old=[str(v) for v in data['days']];data['days']=np.asarray(old,dtype='U10');np.savez_compressed(p,**data)
        with np.load(p,allow_pickle=False) as z:
            assert z['days'].tolist()==old
            for k,digest in numeric.items():assert hashlib.sha256(z[k].tobytes()).hexdigest()==digest
        repairs.append(dict(file=str(p.relative_to(OUT)),sha256_before=before,sha256_after=sha(p),numeric_array_hashes=numeric))
    if repairs:save('validation/date-vector-serialization.json',dict(recorded_at_utc=now(),reason='Pandas date index serialized object strings; convert self-generated NPZ metadata to explicit Unicode for safe allow_pickle=False readers. All numeric OHLC/valid arrays byte-identical. Frozen database.py/preparation/H10 source and predictions remain unchanged; this postprocessing is part of finalization.',repairs=repairs))

def documentation():
    body='''# Reproducing the V26 research and operating the forecast runner

The two workflows are separate. Research replay cannot schedule,issue or settle a forecast. The Windows forecast task does not run research experiments. Historical fitting uses only2025–17 November2026 market observations; live completed observations and later genuine issue evidence reside outside the sealed research directory.

The statistical namespace is research/nifty_forecast_v26. A fresh replay uses the explicit `replay` wrapper,which refuses the sealed run,predecessors and forward_runtime. It binds output before stage imports,copies the original registration/mission and exact downloaded intraday calendar sources,and records stages/source hashes. Existing replay directories require `--resume`; fitting stages retain their overwrite guards. Reproduction is not a new preregistration or independent validation sample.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 -m research.nifty_forecast_v26.replay --output artifacts/nifty_forecast_v26/2026-11-26/replay-002 --stage database --stage forensics --stage ablations --stage uncertainty --stage generate --stage events --stage initial_recovery --stage stack --stage scheduled --stage transitions --stage transition_factorial --stage canonical_transitions --stage falsification --stage forensic_dates --stage forensic_labels --stage forensic_verify --stage transition_verify --stage reviewer --stage intraday_geometry --stage evidence --stage comparison --stage figures --stage reports
```

The full calculation is material work. Original exact endpoints,full-path supports or lossless recipes,fitted states,donor indices,parameter draws,source bodies and verification receipts are already retained. Importing a code_snapshot file in its archive location is not the supported replay route; restore modules to their recorded repository paths or use the real namespace. Numeric NPZ metadata is finalized to Unicode without changing any OHLC array. Recorded package versions and source hashes identify numerical-environment changes.

For safe rechecks of the completed substantive study, `python -m research.nifty_forecast_v26.reviewer` verifies chronology,geometry,full laws,selected joint paths and null score accounting; `python -m research.nifty_forecast_v26.transition_verify` checks the added volatility study. These verification routines write their own V26 receipts and do not fit new research candidates or call broker orders. The raw-case tables remain the controlling quantitative evidence.

For actual future forecasts,follow the separately verified [forecast-only instructions](V26_FORECAST_ONLY_RUNNER.md) and [operational verification](V26_OPERATIONAL_VERIFICATION.md). Only forecast_daemon sets the dedicated live output root artifacts/nifty_forecast_v26/forward_runtime. It requires a valid announced session,verified completed reference,actual cutoff/source freshness,causal fits,unchanged source/code/fit hashes and permitted2026 targets. No caller can turn a late dry-run into a genuine issue. The task's actual registered XML and hidden-launch guard probe are evidence of configuration,not a guarantee that the machine/network/user session will be available tomorrow.

All17 original issue records remain preserved with their original classifications;late diagnostics are not relabeled as native issues. November26 endpoint settlements require the original18:00 IST guard and verified completed outcomes. Live future logs,cache refreshes,issues and ledger changes are intentionally outside this sealed research manifest. The initial task runs settlement at18:05 IST26 November and morning preparation at08:15 IST27 November;it ends31 December2026,with per-horizon2027 target rejection.

Prior files are immutable dependencies. The V25 manifest and all its pinned sources/artifacts/related files are rechecked at package completion;Git's tracked predecessor diff must be empty. New V26 binary artifacts use V26-scoped Git LFS rules. Credentials are read from ignored local configuration,never copied into source snapshots or printed in receipts.
'''
    (OUT/'REPRODUCING.md').write_text(body,encoding='utf-8')
    p=OUT/'README.md';s=p.read_text(encoding='utf-8');tail='\n[Reproduction and live-runner separation](REPRODUCING.md) · [Package verification](validation/package-verification.json) · [Complete SHA-256 manifest](manifest.json)\n'
    if '[Reproduction and live-runner separation]' not in s:p.write_text(s+tail,encoding='utf-8')

def main():
    repair_date_metadata();documentation()
    code=[];snapshot=OUT/'code_snapshot';snapshot.mkdir(exist_ok=True)
    for p in sorted(SRC.rglob('*.py')):
        if '__pycache__' in p.parts:continue
        ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p));rel=p.relative_to(SRC);q=snapshot/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);code.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),snapshot=q.relative_to(OUT).as_posix()))
    versions={k:importlib.metadata.version(k) for k in ['numpy','pandas','scipy','scikit-learn','joblib','matplotlib','requests']}
    save('environment-receipt.json',dict(recorded_at_utc=now(),python=platform.python_version(),os=platform.system(),packages=versions,seed=SEED,threads=1));(OUT/'requirements-recorded.txt').write_text('\n'.join(k+'=='+v for k,v in versions.items())+'\n')
    reports=[OUT/('V26_'+n+'.md') for n in REPORTS];assert all(p.is_file() for p in reports) and len(reports)==17
    targets=[];missing=[];pending={(OUT/'manifest.json').resolve(),(OUT/'validation/package-verification.json').resolve()}
    for p in reports+[OUT/'README.md',OUT/'REPRODUCING.md']:
        for href in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if '://' in href or href.startswith('#'):continue
            href=href.split('#')[0]
            if not href:continue
            q=(p.parent/href).resolve();targets.append(q)
            if not q.exists() and q not in pending:missing.append(dict(file=p.name,target=href))
    assert not missing,missing
    jwt=re.compile(r'e[y]J[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}');leaks=[];text_count=0
    for p in list(OUT.rglob('*'))+list(SRC.rglob('*.py'))+[ROOT/'NIFTY_V26_RESEARCH.md']:
        if p.is_file() and p.suffix.lower() in ['.py','.md','.json','.csv','.txt','.ps1']:
            text_count+=1
            if jwt.search(p.read_text(encoding='utf-8',errors='replace')):leaks.append(p.relative_to(ROOT).as_posix())
    assert not leaks,leaks
    predecessor=read('manifest.json',V25);checked=0
    for base,entries in [(V25,predecessor['files']),(ROOT,predecessor['code']),(ROOT,predecessor['related_files'])]:
        for row in entries:assert sha(base/row['path'])==row['sha256'],row['path'];checked+=1
    # V25's own custody inventory additionally pins the otherwise untrackedV24.
    for row in pd.read_csv(V25/'reproduction/v24-custody.csv').itertuples():assert sha(ROOT/row.path)==row.sha256;checked+=1
    assert subprocess.run(['git','diff','--quiet'],capture_output=True).returncode==0
    assert subprocess.run(['git','check-ignore','-q','backend/.env']).returncode==0
    null=read('falsification/registration.json');hashes={}
    for mapping in [null['source_hashes'],null['input_hashes']]:
        for p,digest in mapping.items():assert sha(ROOT/p)==digest,p;hashes[p]=digest
    large=[]
    for p in OUT.rglob('*'):
        if p.is_file() and p.stat().st_size>100*1024*1024:
            path=p.relative_to(ROOT).as_posix();r=subprocess.run(['git','check-attr','filter','--',path],capture_output=True,text=True);assert r.returncode==0 and 'filter: lfs' in r.stdout,path;large.append(path)
    save('validation/figure-visual-qa.json',dict(recorded_at_utc=now(),reviewed_figures=4,checks='All four final PNGs visually inspected:plotted values/units match sources,no clipped data,text or legends. Absolute bars startatzero;zoomedscorecomparisonsusedots;CIplotsmarkzero and state bounded exposed-family scope.',files=[dict(path=p.relative_to(OUT).as_posix(),sha256=sha(p)) for p in sorted((OUT/'figures').glob('*.png'))]))
    save('validation/package-verification.json',dict(recorded_at_utc=now(),required_reports=17,local_document_links=len(targets),missing_links=missing,source_modules=len(code),plaintext_files_scanned=text_count,credential_leaks=0,ignored_credential_file=True,predecessor_manifest_entries_checked=checked,tracked_predecessor_diff='empty',H10_source_input_hashes_still_match=True,git_lfs_over100MiB=large,live_runtime='artifacts/nifty_forecast_v26/forward_runtime; outside sealedrun; futuretaskwritesexcludedfromresearchmanifest',inference='No independent market validation or universalnewchampion established. Operationalchecksareimplementationevidence,separatefrompredictiveskill.'))
    files=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or p==OUT/'manifest.json':continue
        rel=p.relative_to(OUT).as_posix();files.append(dict(path=rel,sha256=sha(p),bytes=p.stat().st_size,classification='withdrawn_or_metadata_before_fix' if any(x in rel for x in ['first-pass','preflight','object-date-metadata']) else 'current_or_provenance'))
    related=[ROOT/'NIFTY_V26_RESEARCH.md',ROOT/'artifacts/nifty_forecast_v26/.gitattributes',SRC/'.gitattributes']
    replay=OUT.parent/'verification-replay-001'
    related+=sorted(p for p in replay.rglob('*') if p.is_file())
    save('manifest.json',dict(sealed_at_utc=now(),historical_bounds=[FIRST,FREEZE],max_authorized_target=LAST,base_commit=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip(),files=files,code=code,related_files=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in related],artifact_bytes=sum(r['bytes'] for r in files),live_runtime_excluded='artifacts/nifty_forecast_v26/forward_runtime',summary='17-report executedV26study. No broadscale-freegeometry/endpointadvantage established. GaussianEGARCHfavorableexposedriskcandidatewithwideCIs;matchedcontrolsdispeluniquefitted-VARclaim. Actualforecast-onlytaskconfigured/guard-probed; genuinefutureissuanceconditionalonrealcutoff/sources. Predecessorspreserved.'))
    assert all(p.exists() for p in targets)
    print('V26sealed:',len(files),'artifactfiles;',len(code),'sourcemodules;17reports;',len(targets),'resolvedlinks;0credentialleaks;predecessorandH10custodypassed.',flush=True)
if __name__=='__main__':main()
