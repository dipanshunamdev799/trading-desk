"""Required H07 decay-to-historical control, separate from the33-law primary book."""
import copy,joblib
from .common import *
from .database import load
from .generate import simulate,actual_path,risk_score,trailing_risk,HORIZONS,SEGMENTS
from .laws import Law,score,store

def jsonable(value):
    if isinstance(value,dict):return {k:jsonable(v) for k,v in value.items()}
    if isinstance(value,list):return [jsonable(v) for v in value]
    if isinstance(value,(float,np.floating)) and not np.isfinite(value):return None
    return value

def main(repair=False):
    if (OUT/'secondary-controls/cases.csv.gz').exists() and not repair:raise RuntimeError('Preserve completed H07 secondary control')
    if not (OUT/'secondary-controls/registration-amendment.json').exists():save('secondary-controls/registration-amendment.json',dict(recorded_before_control_utc=now(),parent_hypothesis='H07',reason='Complete the explicitly requested fixed decay toward historical expectation, alongside the primary decay toward zero. A secondary implementation-completeness control, no new fitted parameter or penalty sweep.',location='mu(k)=historical_mu+(origin_mu-historical_mu)*0.5**(k/5),k=0..20; historical_mu=0.3*past126mean, identical historical target to primary historical_drift_gjr.',classification='Late exposed required control; outside33primary family andfour-memberH11 selector. No new superiority claim.'))
    f=load();states=joblib.load(OUT/'models/preparation.joblib')['states'];reference=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');reference=reference[(reference.horizon.eq(5)&reference.model.eq('V23_distribution'))|(reference.horizon.eq(21)&reference.model.eq('V23_sign'))]
    rows=[];laws=[];recipes=[];marginals=[];segments=[];risk=[]
    for day in sorted(reference.day.unique()):
        i=f.index.get_loc(day);s=states[i];ss=copy.copy(s);tr=np.asarray(s['training'],int)
        historical=float(.3*f.daily_log.iloc[tr[-126:]].mean());ss['mu']=s['mu']-historical
        p,recipe=simulate(ss,f,i,'ridge_decay5_gjr');p=p.astype(float)
        assert recipe['clipped_daily_returns']==0,'Translation proof requires no bound-clipped base returns'
        previous=np.c_[np.zeros(len(p)),p[:,:-1,3]];r=np.diff(np.c_[np.zeros(len(p)),p[:,:,3]],axis=1)
        assert np.max(abs(r+historical))<.5,'Translation must not cross the registered return bound'
        local=p-previous[:,:,None];upper=local[:,:,1]-np.maximum(local[:,:,0],local[:,:,3]);lower=np.minimum(local[:,:,0],local[:,:,3])-local[:,:,2]
        local[:,:,0]+=recipe['gap_beta']*historical;local[:,:,3]+=historical
        local[:,:,1]=np.maximum(local[:,:,0],local[:,:,3])+upper;local[:,:,2]=np.minimum(local[:,:,0],local[:,:,3])-lower
        new_previous=np.c_[np.zeros(len(p)),np.cumsum(local[:,:-1,3],axis=1)];path=(local+new_previous[:,:,None]).astype(np.float32)
        # GJR consumes return-minus-mu. Adding historical_mu to both preserves
        # every conditional variance and shock, allowing this exact translation
        # of the saved float32 scenario support (up to its declared rounding).
        recipes.append(dict(day=day,model='ridge_decay5_to_historical_gjr',historical_mu=historical,origin_mu=s['mu'],base_mu=ss['mu'],base_recipe=recipe,path_sha256=hashlib.sha256(path.tobytes()).hexdigest(),definition='Deterministic additive translation of float32 base support, then final float32 quantization; not an unrounded analytical path. Conditional residuals/variance unchanged, zero bound crossings.'))
        for row in reference[reference.day.eq(day)].itertuples():
            h=int(row.horizon);law=Law.build(np.expm1(path[:,h-1,3].astype(float)))
            rows.append(dict(day=day,horizon=h,target=row.target,cohort=row.cohort,clock='native_0910',model='ridge_decay5_to_historical_gjr',law=len(laws),**score(law,float(row.actual),h)));laws.append(law)
            risk.append(dict(day=day,horizon=h,cohort=row.cohort,model='ridge_decay5_to_historical_gjr',**risk_score(path[:,:h].astype(float),actual_path(f,i,h),h,trailing_risk(f,i,h))))
        if (reference.day.eq(day)&reference.horizon.eq(21)).any():
            for h in HORIZONS:
                actual=float(np.expm1(f.daily_log.iloc[i:i+h].sum()));law=Law.build(np.expm1(path[:,h-1,3].astype(float)));marginals.append(dict(day=day,horizon=h,model='ridge_decay5_to_historical_gjr',**score(law,actual,h)))
            for a,b in SEGMENTS:
                predicted=path[:,b-1,3].astype(float)-(path[:,a-1,3].astype(float) if a else 0.);actual=float(np.expm1(f.daily_log.iloc[i+a:i+b].sum()));law=Law.build(np.expm1(predicted));segments.append(dict(day=day,first_session=a+1,last_session=b,model='ridge_decay5_to_historical_gjr',**score(law,actual,b-a)))
    write('secondary-controls/cases.csv.gz',pd.DataFrame(rows));store('secondary-controls/laws.npz',laws);save('secondary-controls/path-recipes.json',jsonable(recipes))
    write('secondary-controls/prefix-cases.csv.gz',pd.DataFrame(marginals));write('secondary-controls/segment-cases.csv.gz',pd.DataFrame(segments));write('secondary-controls/risk-cases.csv.gz',pd.DataFrame(risk))
    write('analysis/historical-decay-control.csv',pd.DataFrame(rows).groupby('horizon',as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'),mae=('mae','mean'),coverage80=('cover80','mean'),width80=('width80','mean')))
    print('Required decay-to-historical control:',len(rows),'endpoint laws;all265supports havezero return-bound crossings.',flush=True)

if __name__=='__main__':
    import sys
    main('--recorded-json-repair' in sys.argv)
