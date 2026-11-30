"""Seal the completed V25 record with links,custody,code and environment receipts."""
import ast,importlib.metadata,platform,re,shutil,subprocess
from .common import *
from .laws import load as loadbook

def secondary_check():
    f=pd.read_csv(OUT/'secondary-controls/cases.csv.gz');a,w,o=loadbook('secondary-controls/laws.npz')
    old=OUT/'secondary-controls/partial-json-serialization-failure'
    with np.load(old/'laws.npz') as z:
        for key,value in zip(['atoms','weights','offsets'],[a,w,o]):np.testing.assert_array_equal(z[key],value)
    errors=dict(crps=0.,p=0.,mean=0.)
    for r in f.itertuples():
        lo,hi=o[r.law:r.law+2];x=a[lo:hi];v=w[lo:hi];assert np.isfinite(x).all() and np.isfinite(v).all() and abs(v.sum()-1)<1e-13
        grid=np.sort(np.r_[x,r.actual]);ix=np.searchsorted(x,grid[:-1],side='right');cdf=np.r_[0.,np.cumsum(v)][ix]
        crps=float(np.diff(grid)@((cdf-(grid[:-1]>=r.actual))**2))
        errors['crps']=max(errors['crps'],abs(crps-r.crps));errors['p']=max(errors['p'],abs(v[x>0].sum()-r.p));errors['mean']=max(errors['mean'],abs(x@v-r.mean))
    assert max(errors.values())<1e-12
    epi=pd.read_csv(OUT/'analysis/extreme-episode-definitions.csv');assert len(epi)==8 and (epi.removed_origins>0).all()
    save('validation/secondary-control-verification.json',dict(recorded_at_utc=now(),complete_laws=len(f),independent_cdf_maxima=errors,serialization_repair_law_arrays_byte_identical=True,extreme_episode_definitions=len(epi),status='passed',scope='Additional late H07 completeness control; separate from26718-law independent primary review.'))

def documentation():
    text='''# Reproducing V25

Run commands from the repository root with the recorded Python environment. All V1–V24 source/data files are read-only dependencies. `models/preparation.joblib` and `models/fitted-states.json.gz` retain each chronological state; every endpoint law retains exact atoms/weights. Full OHLC laws are saved directly or reconstructible from retained recipes and their full-support hashes. All historical observations remain research-exposed.

Safe verification of the sealed run:

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 -m research.nifty_forecast_v25.reviewer
python -X utf8 -m research.nifty_forecast_v25.verify
```

Fitting/generation modules reject accidental overwrite. For an isolated reproduction choose a separate new output and execute stages in dependency order; `--resume` must be explicit for an existing replay. The wrapper copies the original registration and mission, preserving their provenance rather than pretending this is a newly preregistered study. It sets the V25 output root before importing any stage and refuses the sealed run or a predecessor directory.

```powershell
python -X utf8 -m research.nifty_forecast_v25.replay --output artifacts/nifty_forecast_v25/2026-11-26/replay-002 --stage reproduce --stage synthetic --stage database --stage models --stage generate --stage diagnostics --stage precision --stage evidence --stage gap_controls --stage contributions --stage risk_references --stage secondary_controls --stage supplemental_evidence --stage falsification --stage figures --stage report
```

`reproduce` also runs prior forensics. Research stages have no broker/order calls. The isolated database-stage smoke test rebuilt all466 rows identically and verified sealed-output rejection/source invariance. The full historical computation is material work; its original complete outputs and checks are already retained. Changed library versions may change numerical fitted states; source/environment receipts let a reviewer identify that difference. Generated figures are static scientific comparisons, with their source CSV map and visual QA recorded.

Native engineering runs separately. See reports14–17 for explicit prepare/stage/issue CLI arguments, source-refresh receipts, calendar and exact cutoff gates. Replaying research does not issue a forecast. The native writer checks the actual clock internally and rejects late issuance; the November26 outputs are missed-cutoff dry-runs. Next-date preparation requires that date's verified completed reference and model-specific dependencies. The full weekly V23 worst-environment17-field correction retains its separate replay blocker.

First-pass statistical code/results and null worlds are retained under engineering-amendments/recursive-first-pass and falsification-first-pass, with the failed corrected-null adapter preflight separate. Those are withdrawn, not eligible alternate winners. The secondary H07 JSON serialization failure preserves its initial valid law arrays and registration; mapping missing feature metadata to JSON null leaves every law array identical. All corrections and late controls are explicit.

The20 requested reports and12 primary leaderboards are linked from README.md. Binary artifacts are scoped to Git LFS by the new V25-only .gitattributes. Credentials remain in ignored local configuration and are excluded from code snapshots and manifests. No recurring automation or orders were created.
'''
    (OUT/'REPRODUCING.md').write_text(text,encoding='utf-8')
    index=OUT/'README.md';body=index.read_text(encoding='utf-8')
    line='\n[Reproduction commands](REPRODUCING.md) · [Package checks](validation/package-verification.json) · [Complete SHA-256 manifest](manifest.json)\n'
    if '[Reproduction commands]' not in body:index.write_text(body+line,encoding='utf-8')

def main():
    secondary_check();documentation()
    code=[];snapshot=OUT/'code_snapshot';snapshot.mkdir(exist_ok=True)
    for p in sorted(SRC.glob('*.py')):
        source=p.read_text(encoding='utf-8-sig');ast.parse(source,filename=str(p));shutil.copy2(p,snapshot/p.name)
        code.append(dict(path=str(p.relative_to(ROOT)).replace('\\','/'),sha256=sha(p),snapshot='code_snapshot/'+p.name))
    versions={k:importlib.metadata.version(k) for k in ['numpy','pandas','scipy','scikit-learn','joblib','matplotlib','requests','lightgbm']}
    save('environment-receipt.json',dict(recorded_at_utc=now(),python=platform.python_version(),platform=platform.system(),machine=platform.machine(),packages=versions,thread_environment=dict(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'),numerical_seed=SEED,meaning='Actual installed versions for the recorded run; no fitted pre2025 state.'))
    requirements='\n'.join(k+'=='+v for k,v in versions.items())+'\n'
    (OUT/'requirements-recorded.txt').write_text(requirements,encoding='utf-8')
    reports=[OUT/('V25_'+n+'.md') for n in REPORTS];assert all(p.is_file() for p in reports) and len(reports)==20
    missing=[];count=0;local_targets=[]
    pending={(OUT/'manifest.json').resolve(),(OUT/'validation/package-verification.json').resolve()}
    for p in reports+[OUT/'README.md',OUT/'REPRODUCING.md']:
        text=p.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if '://' in target or target.startswith('#'):continue
            target=target.split('#')[0]
            if not target:continue
            count+=1
            resolved=(p.parent/target).resolve();local_targets.append(resolved)
            if not resolved.exists() and resolved not in pending:missing.append(dict(document=p.name,target=target))
    assert not missing,missing
    secret=re.compile(r'e[y]J[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}')
    leaks=[];texts=0
    for p in list(OUT.rglob('*'))+list(SRC.glob('*.py'))+[ROOT/'NIFTY_V25_RESEARCH.md']:
        if p.is_file() and p.suffix.lower() in ['.md','.txt','.py','.json','.csv']:
            texts+=1
            if secret.search(p.read_text(encoding='utf-8',errors='replace')):leaks.append(str(p.relative_to(ROOT)))
    assert not leaks,dict(credential_bearing_files=leaks)
    prior=pd.read_csv(OUT/'reproduction/v24-custody.csv')
    for row in prior.itertuples():assert sha(ROOT/row.path)==row.sha256,row.path
    assert subprocess.run(['git','diff','--quiet'],capture_output=True).returncode==0,'Tracked predecessor edits'
    assert subprocess.run(['git','check-ignore','-q','backend/.env']).returncode==0
    large=[]
    for p in OUT.rglob('*'):
        if p.is_file() and p.stat().st_size>100*1024*1024:
            relative=p.relative_to(ROOT).as_posix();r=subprocess.run(['git','check-attr','filter','--',relative],capture_output=True,text=True)
            assert r.returncode==0 and 'filter: lfs' in r.stdout,relative
            large.append(relative.replace('\\','/'))
    core=read('validation/independent-review.json');native=read('pipeline/completion.json')
    save('validation/figure-visual-qa.json',dict(recorded_at_utc=now(),figures=4,inspection='All four rendered images visually inspected. No clipped data/labels. Zoomed comparative scores use dots; synthetic bars use zero baseline and data-driven headroom. Source CSVs retained.',files=[dict(file=str(p.relative_to(OUT)).replace('\\','/'),sha256=sha(p)) for p in sorted((OUT/'figures').glob('*.png'))]))
    save('validation/package-verification.json',dict(recorded_at_utc=now(),required_reports=len(reports),resolved_local_document_links=count,missing_links=missing,parsed_source_modules=len(code),scanned_plaintext_files=texts,credential_leaks=0,ignored_credential_file=True,predecessor_custody_records=len(prior),tracked_predecessor_diff='empty',git_lfs_over100MiB=large,independent_review_status=core.get('status'),native_completion_receipt='pipeline/completion.json',prospective='17 oldissues preserved;0 newgenuineissues;0orders; allNov26issuancesMISSEDCUTOFF; weeklyV23worstenvironmentseparatelyBLOCKEDBYREPLAY.'))
    files=[]
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p.name!='manifest.json':
            relative=str(p.relative_to(OUT)).replace('\\','/')
            files.append(dict(path=relative,bytes=p.stat().st_size,sha256=sha(p),classification='withdrawn_or_failed_preserved' if any(k in relative for k in ['first-pass/','preflight-','serialization-failure/']) else 'current_or_provenance'))
    # Include nested archived manifest files as ordinary artifacts too.
    for p in sorted(OUT.rglob('manifest.json')):
        if p!=OUT/'manifest.json':files.append(dict(path=str(p.relative_to(OUT)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p),classification='preserved_archive_manifest'))
    commit=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    related=[ROOT/'NIFTY_V25_RESEARCH.md',ROOT/'artifacts/nifty_forecast_v25/.gitattributes']
    smoke=OUT.parent/'verification-replay-001'
    related+=sorted(p for p in smoke.rglob('*') if p.is_file())
    save('manifest.json',dict(sealed_at_utc=now(),historical_bounds=[FIRST,FREEZE],maximum_authorized_target=LAST,base_git_commit=commit,files=files,code=code,related_files=[dict(path=str(p.relative_to(ROOT)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in related],artifact_bytes=sum(r['bytes'] for r in files),summary='Completed20-report V25 research. Primary33-law book and corrected39-world nulls are authoritative; late attribution/H07 controls and withdrawn first passes are explicit. No independently validated daily directional improvement. Native10originalconfigs reconstructed; issuecutoffsmissed; separateweeklyV23exactreplayblocker retained.'))
    assert all(p.exists() for p in local_targets),'Finalizer-created link target missing'
    print('V25sealed:',len(files),'artifactfiles;',len(code),'sourcemodules;20reports;',count,'resolveddocumentlinks;0secretleaks;predecessorcustodypassed.',flush=True)

if __name__=='__main__':main()
