"""Final law accounting, source custody and coherent-path verification."""
import gzip,joblib,subprocess
from .common import *
from .database import load
from .generate import simulate,SPECS,SAVED,trailing_risk
from .laws import load as loadbook,piece

def books():
    results=[]
    for folder,case,book in [('primary','cases.csv.gz','laws.npz'),('daily','cases.csv.gz','laws.npz'),('daily','component-cases.csv.gz','component-laws.npz'),('gap-controls','cases.csv.gz','laws.npz'),('gap-controls','daily-cases.csv.gz','daily-laws.npz'),('precision','cases.csv.gz','laws.npz'),('precision','parameter-cases.csv.gz','parameter-laws.npz')]:
        f=pd.read_csv(OUT/folder/case);a,w,o=loadbook(folder+'/'+book)
        assert len(o)==len(f)+1 and o[0]==0 and o[-1]==len(a)==len(w)
        assert np.isfinite(a).all() and np.isfinite(w).all() and np.min(w)>=0 and (a>-1).all()
        errors={k:0. for k in ['mass','p','mean','brier','crps']}
        for row in f.itertuples():
            lo,hi=o[int(row.law):int(row.law)+2];x=a[lo:hi];v=w[lo:hi]
            assert np.all(np.diff(x)>=0)
            y=float(row.actual);p=float(v[x>0].sum());m=float(x@v)
            # Independent CDF-integral identity, rather than pairwise-distance
            # implementation used to score the original finite laws.
            grid=np.sort(np.r_[x,y]);width=np.diff(grid);ix=np.searchsorted(x,grid[:-1],side='right')
            cdf=np.r_[0.,np.cumsum(v)][ix];crps=float(width@np.square(cdf-(grid[:-1]>=y)))
            for k,delta in dict(mass=v.sum()-1,p=p-row.p,mean=m-row.mean,brier=(p-(y>0))**2-row.brier,crps=crps-row.crps).items():errors[k]=max(errors[k],abs(float(delta)))
        assert max(errors.values())<5e-12,(folder,case,errors)
        results.append(dict(cases=folder+'/'+case,laws=len(f),atoms=len(a),independent_cdf_errors=errors))
        print('Complete-law accounting:',folder,case,len(f),flush=True)
    return results

def paths():
    f=load();states=joblib.load(OUT/'models/preparation.joblib')['states'];q=pd.read_csv(OUT/'primary/cases.csv.gz');book=loadbook('primary/laws.npz')
    with gzip.open(OUT/'paths/recipes.json.gz','rt') as z:recipes=json.load(z)
    rec={(r['day'],r['model']):r for r in recipes};npaths=0;matched=0
    for name in SAVED:
        with np.load(OUT/f'paths/joint-{name}.npz') as z:
            for day,p in zip(z['days'],z['ohlc_log_relative']):
                assert np.isfinite(p).all() and (p[:,:,1]>=np.maximum(p[:,:,0],p[:,:,3])).all() and (p[:,:,2]<=np.minimum(p[:,:,0],p[:,:,3])).all()
                assert hashlib.sha256(p.tobytes()).hexdigest()==rec[str(day),name]['path_sha256']
                npaths+=len(p)
                for row in q[q.day.eq(day)&q.model.eq(name)].itertuples():
                    values=np.sort(np.expm1(p[:,row.horizon-1,3].astype(float)))
                    law=piece(book,int(row.law));np.testing.assert_array_equal(values,law.atoms)
                    np.testing.assert_allclose(np.full(len(p),1/len(p)),law.weights,atol=2e-16,rtol=0);matched+=1
        print('OHLC/path-marginal accounting:',name,flush=True)
    replays=[]
    dates=sorted({r['day'] for r in recipes});selected=[dates[0],dates[len(dates)//2],dates[-1]]
    for day in selected:
        i=f.index.get_loc(day)
        for name in SPECS:
            p,r=simulate(states[i],f,i,name)
            assert r['path_sha256']==rec[day,name]['path_sha256'];replays.append(dict(day=day,model=name,path_sha256=r['path_sha256']))
    # The original risk benchmark uses past-h RMS; independently confirm all
    # original primary target thresholds without importing a V14 writer.
    threshold_error={}
    for h in [5,21]:
        t=pd.read_csv(root_for(14)/f'targets-{h}.csv',index_col=0);err=[]
        for day in q.loc[q.horizon.eq(h),'day'].unique():
            i=f.index.get_loc(day);err.append(trailing_risk(f,i,h)-t.at[f.index[i-1],'trailing_at_origin'])
        threshold_error[h]=float(max(abs(np.asarray(err))));assert threshold_error[h]<1e-11
    return dict(saved_scenarios_checked=npaths,endpoint_marginals_checked=matched,reconstructed_recipe_laws=replays,horizon_threshold_errors=threshold_error)

def unchanged():
    old=OUT/'engineering-amendments/recursive-first-pass';a=pd.read_csv(old/'primary/cases.csv.gz');b=pd.read_csv(OUT/'primary/cases.csv.gz')
    ba=loadbook('primary/laws.npz',old);bb=loadbook('primary/laws.npz')
    affected={'state_persistence_gjr','state_mean_revert_gjr','state_fitted_var_gjr','state_reversed_gjr','direct75_state_fitted_var_gjr25'}
    oldrows=a.set_index(['day','horizon','model']);count=0
    for row in b[~b.model.isin(affected)].itertuples():
        r=oldrows.loc[row.day,row.horizon,row.model];x=piece(ba,int(r.law));y=piece(bb,int(row.law))
        np.testing.assert_array_equal(x.atoms,y.atoms);np.testing.assert_array_equal(x.weights,y.weights);count+=1
    return dict(byte_identical_unaffected_primary_laws=count,corrected_model_ids=sorted(affected),original_primary_laws=len(a),corrected_primary_laws=len(b))

def custody():
    previous=pd.read_csv(OUT/'reproduction/v24-custody.csv')
    for r in previous.itertuples():assert sha(ROOT/r.path)==r.sha256,r.path
    result=subprocess.run(['git','diff','--exit-code','--','research','artifacts','NIFTY_V24_RESEARCH.md'],capture_output=True)
    assert result.returncode==0,'Tracked predecessor edits found'
    f=load();assert f.index.min()>=FIRST and f.index.max()==FREEZE
    for i,s in joblib.load(OUT/'models/preparation.joblib')['states'].items():
        assert s['latest_mature_ns']<int(f.snapshot_ns.iloc[i]);assert max(s['training'])<i
    return dict(v24_custody_entries_rechecked=len(previous),tracked_predecessor_diff='empty',historical_bounds=[f.index.min(),f.index.max()],no_pre2025_warmup=True)

def main():
    r=dict(recorded_at_utc=now(),books=books(),coherent_paths=paths(),correction_accounting=unchanged(),custody=custody())
    save('validation/final-statistical-verification.json',r)
    print('All complete-law,coherent-path,correction and predecessor custody checks passed.',flush=True)

if __name__=='__main__':main()
