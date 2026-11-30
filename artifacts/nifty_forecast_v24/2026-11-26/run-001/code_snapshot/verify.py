"""Verify saved laws, training chronology, immutable predecessors and reports."""
import gzip,re,subprocess,unittest,io
from .common import *
from .laws import Law,load,store
from .test_contracts import DistributionContracts,TransportContracts

def book_check(cases,book):
    f=pd.read_csv(OUT/cases);a,w,o=load(book)
    assert len(o)==len(f)+1 and int(o[-1])==len(a)==len(w)
    assert np.array_equal(f.law,np.arange(len(f))) and np.isfinite(a).all() and np.isfinite(w).all() and w.min()>=0
    mass=np.add.reduceat(w,o[:-1]);p=np.add.reduceat(w*(a>0),o[:-1]);mean=np.add.reduceat(w*a,o[:-1])
    for v,target in [(mass,np.ones(len(f))),(p,f.p),(mean,f['mean'])]:np.testing.assert_allclose(v,target,atol=2e-11,rtol=0)
    np.testing.assert_allclose((p-f.actual.gt(0))**2,f.brier,atol=2e-11,rtol=0)
    differences=[];sample_count=0
    for r in f.itertuples(index=False):
        lo,hi=o[r.law:r.law+2];law=Law(a[lo:hi],w[lo:hi])
        assert np.all(np.diff(law.atoms)>=0) and law.atoms.min()>-1
        error=abs(law.crps(r.actual)-r.crps);assert error<3e-10
        differences.append(error)
        if r.law%997==0:
            pair=np.abs(law.atoms[:,None]-law.atoms[None,:])
            independent=float(law.weights@abs(law.atoms-r.actual)-.5*law.weights@pair@law.weights)
            assert abs(independent-r.crps)<3e-10;sample_count+=1
    return dict(case_file=cases,laws=len(f),atoms=len(a),maximum_crps_error=max(differences),independent_pairwise_crps_checks=sample_count)

def main(final=False):
    suites=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in [DistributionContracts,TransportContracts]])
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suites)
    (OUT/'contract-test-results.txt').write_text(stream.getvalue(),encoding='utf-8')
    if not result.wasSuccessful():raise AssertionError(stream.getvalue())
    # The engineering-only bracket/nearest mismatch was never issued. Retain
    # its complete law as well as its original receipt, reconstructing it from
    # the exact unchanged phase support and the saved bracket-IV ingredient.
    from .native_current import grid
    from .pipeline import native_v14
    a0,w0,o0=load('pipeline/current-phase-laws.npz')
    old_phase=Law(a0[o0[0]:o0[1]],w0[o0[0]:o0[1]])
    values,mu,sd=grid(old_phase)
    bad,_=native_v14(5,values,mu,sd,read('pipeline/current-option-replay.json')['iv_bracket'],0.)
    original=read('pipeline/superseded-weekly-bracket-iv-dry-run.json')['original']
    assert abs(bad.moments()[0]-original['mean'])<2e-12 and abs(bad.positive()-original['p'])<2e-12
    store('pipeline/superseded-weekly-bracket-iv-law.npz',[bad])
    lawchecks=[book_check(c,b) for c,b in [('probability-cases.csv.gz','probability-laws.npz'),('benchmark-cases.csv.gz','benchmark-laws.npz'),('multihorizon-calibration-cases.csv.gz','multihorizon-laws.npz')]]
    # Two tables share one falsification law book; check it as one exact index.
    challenges=pd.concat([pd.read_csv(OUT/'training-episode-exclusion-cases.csv.gz'),pd.read_csv(OUT/'additional-falsification-cases.csv.gz')],ignore_index=True).sort_values('law')
    write('falsification-all-cases.csv.gz',challenges)
    lawchecks.append(book_check('falsification-all-cases.csv.gz','falsification-laws.npz'))
    f=pd.read_csv(OUT/'probability-cases.csv.gz')
    for h,counts in [(5,[173,92]),(21,[141,76])]:
        for name,g in f[f.horizon.eq(h)].groupby('model'):
            assert g.groupby('cohort').size().reindex(['early','later']).tolist()==counts
    assert f.day.ge(FIRST).all() and f.target.le(FREEZE).all() and f.mature_ns.gt(f.issue_ns).all()
    with gzip.open(OUT/'training-receipts.jsonl.gz','rt',encoding='utf-8') as inp:
        receipts=[json.loads(line) for line in inp]
    for r in receipts:
        assert r['latest_donor_maturity']<r['snapshot_ns']<r['issue_ns']
        if r['latest_training_maturity'] is not None:assert r['latest_training_maturity']<r['snapshot_ns']
        assert all(FIRST<=d<r['day'] for d in r['training_days'])
    old=read('forward/preserved-v23-ledger.json');nowledger=read('forward-ledger.json')
    assert old==read('forward-ledger.json',V23)
    assert nowledger['preserved_issues']==17 and len(nowledger['new_issues'])==0
    for v in nowledger['preserved_v23_issue_laws']:assert sha(V23/v['law'])==v['law_sha256']
    assert len(nowledger['settlements'])==1
    opening=nowledger['settlements'][0]
    assert abs(opening['realized_gap']-(opening['realized_open']/opening['reference_close']-1))<1e-13
    # Recheck every predecessor receipt against the CURRENT checkout, including
    # its explicit CRLF-only transport handling from the initial custody audit.
    custody=pd.read_csv(OUT/'predecessor-custody.csv')
    fields=list(custody)
    pathfield=next(k for k in ['file','path'] if k in fields)
    hashfield=next(k for k in ['checkout_sha256','current_sha256','actual_sha256','working'] if k in fields)
    for r in custody.to_dict('records'):
        assert sha(ROOT/r[pathfield])==r[hashfield],r[pathfield]
    tracked=subprocess.run(['git','diff','--name-only','HEAD'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.splitlines()
    assert not tracked,'Unexpected modification to a tracked predecessor: '+str(tracked)
    for p in SRC.glob('*.py'):compile(p.read_text(encoding='utf-8'),str(p),'exec')
    stats=dict(verified_at_utc=now(),contract_tests=result.testsRun,failures=0,law_checks=lawchecks,chronological_fit_receipts=len(receipts),
        protected_predecessor_files=len(custody),genuine_preserved_issues=17,new_issues=0,opening_settlements=1,
        native_v14_historical_replays=read('pipeline/historical-replay.json')['native_v14_forecasts'],
        current_verified_v14_cores=len(read('pipeline/current-data-dry-run.json')['verified_current_cores']),
        downstream_native_status='Not certified; current corporate/positioning/constituent corrections remain blocked.',orders=0,final=final)
    if final:
        for name in REPORTS:
            path=OUT/f'V24_{name}.md';body=path.read_text(encoding='utf-8');assert len(body)>900,path.name
        for path in [*OUT.glob('*.md'),SRC/'README.md',ROOT/'NIFTY_V24_RESEARCH.md']:
            for link in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
                if not link.startswith(('http','#')) and link!='manifest.json':assert (path.parent/link).is_file(),(path.name,link)
        stats['reports']=len(REPORTS)
    save('verification-receipt.json',stats)
    if final:
        import shutil
        for p in SRC.glob('*'):
            if p.is_file():
                dest=OUT/'code_snapshot'/p.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(p,dest)
        files=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='manifest.json']
        code=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in sorted(SRC.glob('*')) if p.is_file()]
        save('manifest.json',dict(stats=stats,files=files,code=code))
    print(json.dumps(stats,indent=2),flush=True)

if __name__=='__main__':
    import sys
    main('--final' in sys.argv)
