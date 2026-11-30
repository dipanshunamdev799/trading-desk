"""Read-only predecessor custody, exact law replay and V23 attribution."""
from .common import *
from .laws import Law,load,piece,score,store

def custody(root,entries,kind):
    result=[]
    for entry in entries:
        name=entry.get('path',entry.get('file'))
        path=root/name
        actual=sha(path);recorded=entry['sha256'];mode='byte exact'
        if actual!=recorded:
            value=path.read_bytes()
            lf=value.replace(b'\r\n',b'\n')
            assert path.suffix in ['.md','.json','.csv','.py','.txt','.ps1'] and recorded in [hashlib.sha256(lf).hexdigest(),hashlib.sha256(lf.replace(b'\n',b'\r\n')).hexdigest()],(kind,name,'unexplained hash mismatch')
            mode='Git LF/CRLF conversion only'
        result.append(dict(family=kind,path=str(path.relative_to(ROOT)),recorded=recorded,working=actual,status=mode))
    return result

def replay_cases(root,casefile,lawfile):
    cases=pd.read_csv(root/casefile)
    book=load(lawfile,root)
    a,w,o=book
    assert len(o)==len(cases)+1 and o[-1]==len(a)==len(w)
    assert np.isfinite(a).all() and (a>-1).all() and np.isfinite(w).all() and (w>=0).all()
    maxima={k:0. for k in ['mass','p','mean','crps','brier']}
    for row in cases.itertuples(index=False):
        i,j=o[int(row.law):int(row.law)+2]
        x,q=a[i:j],w[i:j]
        assert len(x) and np.all(np.diff(x)>=-1e-12)
        p=float(q[x>0].sum());mu=float(q@x)
        crps=float(q@abs(x-row.actual)-np.sum(q*x*(2*np.cumsum(q)-q-1)))
        for k,value in [('mass',q.sum()-1),('p',p-row.p),('mean',mu-row.mean),('crps',crps-row.crps),('brier',(p-(row.actual>0))**2-row.brier)]:
            maxima[k]=max(maxima[k],abs(value))
    assert max(maxima.values())<2e-9,maxima
    assert cases.day.ge(FIRST).all() and cases.target.le(FREEZE).all()
    assert cases.loc[cases.last_mature_ns.gt(0),'last_mature_ns'].lt(cases.loc[cases.last_mature_ns.gt(0),'issue_ns']).all() if 'last_mature_ns' in cases else True
    return cases,book,maxima

def main():
    register()
    m=read('manifest.json',V23);m22=read('manifest.json',V22)
    hashes=custody(V23,m['files'],'V23 files')+custody(ROOT,m['code'],'V23 source')
    hashes+=custody(V22,m22['files'],'V22 files')
    write('predecessor-custody.csv',pd.DataFrame(hashes))
    cases,book,maximum=replay_cases(V23,'v23-return-cases.csv.gz','v23-return-laws.npz')
    print('Replayed all',len(cases),'V23 complete laws',maximum,flush=True)
    matched,matched_book,matched_max=replay_cases(V23,'matched-expert-cases.csv.gz','matched-expert-laws.npz')
    rows=[];laws=[]
    def add(row,law,model):
        rows.append(dict(horizon=row.horizon,clock=row.clock,day=row.day,target=row.target,reference=row.reference,
            cohort=row.cohort,issue_ns=int(row.issue_ns),mature_ns=int(row.mature_ns),model=model,source_model=getattr(row,'model',getattr(row,'expert','')),
            law=len(laws),**score(law,row.actual,int(row.horizon))))
        laws.append(law)
    selection={5:['V22/exact_v14','V22/v18_corporate_native','V22/omit_latest_21_training_origins','V22/anchor_asymmetry',
                  'V22/secondary_location_beyond_gift','V22/secondary_location_domestic_only','V22/parent_location_domestic_only'],
               21:['V22/exact_v14','V22/v19_position_native','V22/smooth5','V22/anchor_aggregate_position','V22/parent_mixture_foreign_tail']}
    for row in matched[matched.clock.eq('native_0910')].itertuples(index=False):
        if row.expert in selection[row.horizon]:add(row,piece(matched_book,int(row.law)),row.expert)
    want=['residual_worst_environment','component_location_only','component_historical_shape_only','protected_distribution','protected_direction']
    native=cases[cases.clock.eq('native_0910')&cases.model.isin(want)]
    for row in native.itertuples(index=False):add(row,piece(book,int(row.law)),'V23/'+row.model)
    # The supplemental V23 sign law was saved as a recipe plus case scores; reconstruct its exact weights.
    for h in [5,21]:
        t=native[native.horizon.eq(h)]
        for day,g in t.groupby('day',sort=True):
            r=g[g.model.eq('protected_distribution')].iloc[0]
            donor=g[g.model.eq('component_historical_shape_only')].iloc[0]
            law=piece(book,int(r.law)).reweight_sign(float(donor.p))
            add(r,law,'V23/parent_with_domestic_sign_mass')
    f=pd.DataFrame(rows)
    write('benchmark-cases.csv.gz',f);store('benchmark-laws.npz',laws)
    leaderboard=f.groupby(['horizon','model'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'),probability=('p','mean'))
    write('benchmark-leaderboard.csv',leaderboard)
    monthly=f[f.horizon.eq(21)]
    p=monthly[monthly.model.eq('V22/anchor_aggregate_position')].set_index('day')
    b=monthly[monthly.model.eq('V23/component_historical_shape_only')].set_index('day').reindex(p.index)
    decomposition=[]
    for label,ids in [('combined',p.index),*[(k,g.index) for k,g in p.groupby('cohort')]]:
        err=p.loc[ids].p-p.loc[ids].actual.gt(0)
        change=b.loc[ids].p-p.loc[ids].p
        mean=float(change.mean())
        average=float(-2*err.mean()*mean-mean**2)
        specific=float(-2*np.mean((err-err.mean())*(change-mean))-np.var(change))
        gain=float((p.loc[ids].brier-b.loc[ids].brier).mean())
        assert abs(average+specific-gain)<2e-12
        decomposition.append(dict(scope=label,n=len(ids),parent_p=p.loc[ids].p.mean(),corrected_p=b.loc[ids].p.mean(),actual_p=p.loc[ids].actual.gt(0).mean(),gain=gain,average_probability_gain=average,date_specific_gain=specific))
    write('reproduced-shape-attribution.csv',pd.DataFrame(decomposition))
    for name in ['original-horizon-search-adjusted-intervals.csv.gz','leave-episodes-out.csv.gz','disjoint-phase-comparisons.csv.gz','domestic-shape-attribution-intervals.csv','larger-simulation-path-summary.csv','path-risk-leaderboard.csv','parameter-and-source-uncertainty-summary.csv']:
        old=pd.read_csv(V23/name)
        write('reproduced-v23-'+name,old)
    save('reproduction-receipt.json',dict(replayed_v23_laws=len(cases),replayed_matched_expert_laws=len(matched),maximum_differences=maximum,
        matched_maximum_differences=matched_max,source_hashes=len(hashes),checkout_line_ending_conversions=sum(r['status']!='byte exact' for r in hashes),
        complete_benchmark_laws=len(laws),attribution_formula='For error e=p-y and change d=p_new-p: gain=-2 E[e] E[d]-(E[d])^2 -2 Cov(e,d)-Var(d), ddof=0.',
        coefficient='No evaluation-sample base rate enters any earlier forecast. This decomposition is hindsight attribution only.',
        prior_source_scripts=len(m['code']),prior_reports=18,all_predecessor_writers_invoked=False))
    print('Recovered',len(laws),'complete matched benchmark laws and exact monthly attribution.',flush=True)

if __name__=='__main__':
    main()
