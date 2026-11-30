"""Simulate daily conditional laws, never substitute subsequently observed states."""
import gzip,joblib
from scipy.special import ndtr,stdtrit
from .common import *
from .database import load,FIELDS
from .models import apply,standardize_state
from .laws import Law,mix,score,store
from research.nifty_forecast_v23.paths import profile

SPECS={
 'zero_fixed_gaussian':('zero','fixed','normal','hold'),
 'zero_fixed_student':('zero','fixed','student','hold'),
 'zero_garch_student':('zero','garch','student','hold'),
 'zero_gjr_student':('zero','gjr','student','hold'),
 'zero_egarch_student':('zero','egarch','student','hold'),
 'zero_iv_student':('zero','iv','student','hold'),
 'zero_iv_gjr_mix':('zero','iv_gjr','student','hold'),
 'ridge_fixed_gaussian':('ridge','fixed','normal','hold'),
 'ridge_gjr_student':('ridge','gjr','student','hold'),
 'ridge_decay5_gjr':('decay','gjr','student','hold'),
 'historical_drift_gjr':('history','gjr','student','hold'),
 'filtered_location_gjr':('filtered','gjr','student','hold'),
 'gas_location':('gas_location','gas_location','student','hold'),
 'gas_scale_zero':('zero','gas_scale','student','hold'),
 'gas_location_scale':('gas_joint','gas_joint','student','hold'),
 'zero_gjr_empirical':('zero','gjr','empirical','hold'),
 'ridge_gjr_empirical':('ridge','gjr','empirical','hold'),
 'ridge_gjr_symmetric':('ridge','gjr','symmetric','hold'),
 'ridge_gjr_skew_student':('ridge','gjr','skew_student','hold'),
 'state_persistence_gjr':('state','gjr','joint','hold'),
 'state_mean_revert_gjr':('state','gjr','joint','zero'),
 'state_fitted_var_gjr':('state','gjr','joint','estimated'),
 'state_reversed_gjr':('state','gjr','joint','reversed'),
 'state_random_gjr':('random','gjr','student','random'),
 'parameter_mixture_gjr':('bootstrap','gjr','student','hold'),
}
SAVED=['zero_gjr_student','ridge_gjr_student','gas_location_scale','state_fitted_var_gjr']
HORIZONS=[1,3,5,10,15,21]
SEGMENTS=[(0,1),(1,3),(3,5),(5,10),(10,15),(15,21)]

def common_random(i,n,seed=0):
    rng=np.random.default_rng(SEED+1777*i+seed)
    normal=rng.normal(size=(n,21));uniform=ndtr(normal).clip(1e-7,1-1e-7)
    return dict(normal=normal,student=stdtrit(6,uniform)*np.sqrt(4/6),uniform=uniform,
        donors=rng.random((n,21)),random_states=rng.normal(size=(n,21,4)),seed=SEED+1777*i+seed)

def simulate(state,frame,i,name,n=1024,seed=0,random=None):
    location,scale_kind,shape,transition=SPECS[name]
    panel=common_random(i,n,seed) if random is None else random
    tr=np.asarray(state['training'],int);r=frame.daily_log.to_numpy();s=state['sigma'];ridge=state['ridge']
    empirical=np.asarray(state['empirical']);sym=np.r_[empirical,-empirical]
    distribution=sym if shape=='symmetric' else empirical
    shock=panel['normal'] if shape=='normal' else panel['student']
    if shape in ['empirical','symmetric']:shock=distribution[np.minimum((panel['uniform']*len(distribution)).astype(int),len(distribution)-1)]
    if shape=='skew_student':
        pos=empirical[empirical>0];neg=empirical[empirical<0]
        ratio=np.clip((np.std(pos) if len(pos)>5 else 1)/(np.std(neg) if len(neg)>5 else 1),.7,1.4)
        factor=1+.5*(ratio-1)
        raw=panel['student']*np.where(panel['student']>=0,factor,1/factor)
        reference=stdtrit(6,(np.arange(2049)+.5)/2049)*np.sqrt(4/6)
        ref=reference*np.where(reference>=0,factor,1/factor)
        shock=(raw-ref.mean())/ref.std()
    varspec=state['process'].get(scale_kind,state['process']['gjr']);v=np.full(n,varspec['next_variance'])
    if scale_kind=='fixed':v[:]=s*s
    if scale_kind=='iv':v[:]=state['iv_sigma']**2
    gkey=scale_kind[4:] if scale_kind.startswith('gas_') else None
    gkey='joint' if gkey=='joint' else gkey
    gas=state['gas'].get(gkey) if gkey else None
    if gas is not None:v[:]=gas['next_sigma']**2
    loc=np.full(n,state['gas']['location' if location=='gas_location' else 'joint']['next_mu']) if location in ['gas_location','gas_joint'] else np.full(n,state['mu'])
    filtered=0.;variance=s*s/60
    for value in r[tr]:
        variance+=s*s/270;gain=variance/(variance+s*s);filtered=.97*(filtered+gain*(value-filtered));variance*=(1-gain)
    xraw=np.repeat(np.asarray(state['feature_row'])[None,:],n,axis=0)
    # The Ridge response and feature were defined using trailing sample SD,
    # not conditional GJR noise SD. Keep that definition inside every scenario.
    history=np.repeat(r[i-21:i][None,:],n,axis=0)
    assert history.shape==(n,21) and np.isfinite(history).all()
    tstate=state['transition'];center=np.asarray(tstate['center']);spread=np.asarray(tstate['scale']);A=np.asarray(tstate['A']);eres=np.asarray(tstate['residuals'])
    z=np.clip((np.where(np.isfinite(xraw[:,:4]),xraw[:,:4],center)-center)/spread,-4,4)
    ids=np.minimum((panel['donors']*len(tr)).astype(int),len(tr)-1);donors=tr[ids]
    close=frame.close.to_numpy();op=frame.open.to_numpy();hi=frame.high.to_numpy();lo=frame.low.to_numpy()
    sigmas=np.maximum(frame.trailing_sigma.to_numpy(),.002)
    gaps=frame.overnight_log.to_numpy();cash=frame.regular_log.to_numpy()
    beta=float(np.clip(np.cov(gaps[tr],r[tr],ddof=0)[0,1]/max(np.var(r[tr]),1e-8),-.5,1.5))
    gap_resid=(gaps-beta*r)/sigmas
    upper=np.maximum(0,np.log(hi/op)-np.maximum(cash,0))/sigmas
    lower=np.maximum(0,np.minimum(cash,0)-np.log(lo/op))/sigmas
    path=np.empty((n,21,4));returns=np.empty((n,21));level=np.zeros(n);clipped=0;variance_limits=0
    boot_id=np.arange(n)%16
    for k in range(21):
        variance_limits+=int(np.sum((v<.0015**2)|(v>.08**2)))
        sigma=np.sqrt(v.clip(.0015**2,.08**2))
        if scale_kind=='iv_gjr':sigma=np.sqrt(.5*v+.5*state['iv_sigma']**2)
        if location=='zero':mu=np.zeros(n)
        elif location=='history':mu=np.full(n,.3*np.mean(r[tr[-126:]]))
        elif location=='filtered':mu=np.full(n,np.clip(filtered,-.004,.004))
        elif location=='decay':mu=np.full(n,state['mu']*.5**(k/5))
        elif location in ['gas_location','gas_joint']:mu=loc
        elif location=='state':
            if k and transition!='hold':xraw[:,:4]=z*spread+center
            trailing_sd=np.maximum(history.std(axis=1,ddof=1),.002)
            xraw[:,4]=history[:,-1];xraw[:,5]=np.log(trailing_sd)
            mu=np.clip(apply(ridge,xraw)*trailing_sd,-.004,.004)
            if k==0:assert np.max(abs(mu-state['mu']))<1e-13
        elif location=='bootstrap':
            # One sampled unknown coefficient vector remains fixed for all21
            # sessions of each scenario, not independently redrawn each day.
            mu=np.empty(n)
            for b in range(16):mu[boot_id==b]=np.clip(apply(state['bootstrap'][b],state['feature_row'])*s,-.004,.004)
        elif location=='random':
            mu=np.full(n,state['mu'])+.00035*np.tanh(z[:,0])
        else:mu=np.full(n,state['mu'])
        innovation=shock[:,k]
        joint_index=np.minimum((panel['uniform'][:,k]*len(eres)).astype(int),len(eres)-1)
        if shape=='joint':innovation=eres[joint_index,0]
        unbounded=mu+sigma*innovation;clipped+=int(np.sum(abs(unbounded)>.5))
        observed=np.clip(unbounded,-.5,.5)
        gap=beta*observed+sigma*gap_resid[donors[:,k]]
        opening=level+gap;ending=level+observed
        path[:,k,0]=opening;path[:,k,3]=ending
        path[:,k,1]=np.maximum(opening,ending)+sigma*upper[donors[:,k]]
        path[:,k,2]=np.minimum(opening,ending)-sigma*lower[donors[:,k]]
        returns[:,k]=observed;level=ending
        history[:,:-1]=history[:,1:];history[:,-1]=observed
        # Every update below consumes simulated returns/states only.
        if scale_kind in ['gjr','garch','iv_gjr']:
            q=(observed-mu)*100
            v=(varspec['omega']+(varspec['alpha']+varspec['gamma']*(q<0))*q*q+varspec['beta']*(v*10000))/10000
        elif scale_kind=='egarch':
            zz=(observed-mu)/np.sqrt(v.clip(.0015**2));lv=np.log((v*10000).clip(.018,70))
            lv=(1-varspec['beta'])*varspec['mu']+varspec['beta']*lv+varspec['alpha']*(abs(zz)-.75)+varspec['leverage']*zz
            v=np.exp(lv.clip(-5,5))/10000
        elif gas is not None:
            zz=(observed-mu)/sigma;gains=gas['gains']
            if location in ['gas_location','gas_joint']:loc=np.clip(.97*loc+gains[0]*sigma*7*zz/(4+zz*zz),-.004,.004)
            if scale_kind!='gas_location':
                logsd=.97*np.log(sigma)+.03*np.log(gas['base_sigma'])+gains[1]*(7*zz*zz/(4+zz*zz)-1)
                v=np.exp(2*logsd.clip(np.log(.0015),np.log(.05)))
        if location in ['state','random']:
            if transition=='estimated':z=np.clip(z@A+eres[joint_index,1:],-4,4)
            elif transition=='reversed':z=np.clip(-z@A+eres[joint_index,1:],-4,4)
            elif transition=='zero':z*=.5
            elif transition=='random':z=.85*z+np.sqrt(1-.85**2)*panel['random_states'][:,k,:]
    saved=path.astype(np.float32)
    return saved,dict(seed=panel['seed'],draws=n,training_indices=tr.tolist(),latest_training_maturity=state['latest_mature_ns'],
        gap_beta=beta,endpoint_clip_log=[-.5,.5],clipped_daily_returns=clipped,variance_limit_hits=variance_limits,model=name,location=location,scale=scale_kind,shape=shape,state_transition=transition,
        path_sha256=hashlib.sha256(saved.tobytes()).hexdigest(),future_information='No actual future data; all exogenous states held,excluded or simulated from past joint residuals.',
        current_feature_row=np.asarray(state['feature_row']).tolist())

def trailing_risk(frame,i,h):
    """Original V14 event benchmark: annualized past-h RMS, not sample SD21."""
    return float(np.sqrt(252*np.mean(frame.daily_log.iloc[i-h:i].to_numpy()**2)))

def actual_path(frame,i,h):
    origin=frame.previous_close.iloc[i]
    return np.log(frame.iloc[i:i+h][['open','high','low','close']].to_numpy(float)/origin)[None,:,:]

def risk_score(path,actual,h,trailing):
    p=profile(path);a={k:float(v[0]) for k,v in profile(actual).items()};row={}
    for k in ['terminal','rv','range','drawdown','path_high','path_low']:
        law=Law.build(p[k]);m=law.moments()[0];ql,qh=law.quantiles([.1,.9])
        row[k+'_crps']=law.crps(a[k]);row[k+'_mae']=abs(m-a[k]);row[k+'_mean']=m;row[k+'_cover80']=int(ql<=a[k]<=qh);row[k+'_width80']=qh-ql
    for label,condition,event in [('expansion',p['rv']>1.25*trailing,a['rv']>1.25*trailing),('contraction',p['rv']<.8*trailing,a['rv']<.8*trailing),('range_tail',p['range']>(.04 if h==5 else .08),a['range']>(.04 if h==5 else .08))]:
        prob=float(np.mean(condition));row[label+'_p']=prob;row[label+'_brier']=(prob-event)**2
    ratio=(a['rv']/max(row['rv_mean'],1e-6))**2;row['variance_qlike']=ratio-np.log(ratio)-1
    barrier=.015 if h==5 else .04
    for side,column,cut in [('up',1,np.log1p(barrier)),('down',2,np.log1p(-barrier))]:
        hit=path[:,:,column]>=cut if side=='up' else path[:,:,column]<=cut
        observed=actual[0,:,column]>=cut if side=='up' else actual[0,:,column]<=cut
        first=np.where(hit.any(axis=1),hit.argmax(axis=1)+1,h+1);obs=int(observed.argmax()+1) if observed.any() else h+1
        row[side+'_touch_brier']=(float(hit.any(axis=1).mean())-(obs<=h))**2
        row[side+'_first_passage_crps']=Law.build(first).crps(obs)
    return row

def main():
    if (OUT/'primary/cases.csv.gz').exists():raise RuntimeError('Preserve completed recursive experiment')
    f=load();prep=joblib.load(OUT/'models/preparation.joblib');states=prep['states'];pos={d:i for i,d in enumerate(f.index)}
    benchmarks=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz')
    reference={h:benchmarks[benchmarks.horizon.eq(h)&benchmarks.model.eq('V23_distribution' if h==5 else 'V23_sign')].sort_values('day').reset_index(drop=True) for h in [5,21]}
    books={};npz=np.load(OUT/'reproduction/benchmark-laws.npz');aa,ww,oo=[npz[k] for k in ['atoms','weights','offsets']]
    for h,table in reference.items():books[h]={r.day:Law(aa[oo[r.law]:oo[r.law+1]],ww[oo[r.law]:oo[r.law+1]]) for r in table.itertuples()}
    origins=sorted(set(reference[5].day)|set(reference[21].day));rows=[];laws=[];paths=[];marginals=[];segments=[];recipes=[]
    retained={name:[] for name in SAVED};members=[]
    for count,day in enumerate(origins):
        i=pos[day];state=states[i];common=common_random(i,1024)
        hcases={h:table[table.day.eq(day)].iloc[0] for h,table in reference.items() if day in set(table.day)}
        generated={}
        for name in SPECS:
            path,recipe=simulate(state,f,i,name,random=common);recipes.append(dict(day=day,origin_index=i,**recipe));generated[name]=path
            if name in SAVED:retained[name].append(path)
            for h,r in hcases.items():
                law=Law.build(np.expm1(path[:,h-1,3].astype(float)))
                actual=float(r.actual);computed=float(np.expm1(f.daily_log.iloc[i:i+h].sum()))
                assert abs(actual-computed)<2e-8
                rows.append(dict(day=day,horizon=h,target=r.target,cohort=r.cohort,clock='native_0910',model=name,law=len(laws),active=True,issue_ns=int(r.issue_ns),mature_ns=int(r.mature_ns),last_mature_ns=state['latest_mature_ns'],**score(law,actual,h)))
                laws.append(law)
                if name in SAVED or name in ['zero_fixed_gaussian','zero_egarch_student','parameter_mixture_gjr','state_persistence_gjr','state_mean_revert_gjr','state_reversed_gjr']:
                    risk=risk_score(path[:,:h].astype(float),actual_path(f,i,h),h,trailing_risk(f,i,h))
                    paths.append(dict(day=day,horizon=h,target=r.target,cohort=r.cohort,model=name,clock='native_0910',**risk))
            if 21 in hcases:
                for h in HORIZONS:
                    actual=float(np.expm1(f.daily_log.iloc[i:i+h].sum()));law=Law.build(np.expm1(path[:,h-1,3].astype(float)))
                    marginals.append(dict(day=day,horizon=h,cohort=hcases[21].cohort,model=name,joint=True,**score(law,actual,h)))
                for a,b in SEGMENTS:
                    predicted=path[:,b-1,3].astype(float)-(path[:,a-1,3].astype(float) if a else 0.)
                    actual=float(np.expm1(f.daily_log.iloc[i+a:i+b].sum()));law=Law.build(np.expm1(predicted))
                    segments.append(dict(day=day,first_session=a+1,last_session=b,model=name,cohort=hcases[21].cohort,**score(law,actual,b-a)))
        # Direct heads use only earlier PREQUENTIAL head errors, not training-fit residuals.
        for h,r in hcases.items():
            for training_h in [1,3,5,21,'pooled']:
                head=state['heads'].get(training_h)
                if head is None:continue
                mu=head['mu_daily']*h
                residuals=[]
                for j in sorted(states):
                    if j+h>i or training_h not in states[j]['heads']:continue
                    past=states[j];err=(f.daily_log.iloc[j:j+h].sum()-h*past['heads'][training_h]['mu_daily'])/(past['sigma']*np.sqrt(h))
                    residuals.append(float(err))
                residuals=np.array(residuals[-252:])
                if len(residuals)<30:residuals=common['student'][:,0]
                # Keep prequential bias in direct residuals, with fixed half shrink.
                residuals=residuals-.5*residuals.mean()
                law=Law.build(np.expm1(np.clip(mu+state['sigma']*np.sqrt(h)*residuals,-2,1)))
                rows.append(dict(day=day,horizon=h,target=r.target,cohort=r.cohort,clock='native_0910',model='head_'+str(training_h)+'_direct',law=len(laws),active=True,issue_ns=int(r.issue_ns),mature_ns=int(r.mature_ns),last_mature_ns=state['latest_mature_ns'],**score(law,float(r.actual),h)));laws.append(law)
            for generator in ['zero_gjr_student','gas_location_scale','state_fitted_var_gjr']:
                daily=Law.build(np.expm1(generated[generator][:,h-1,3].astype(float)))
                law=mix([books[h][day],daily],[.75,.25])
                rows.append(dict(day=day,horizon=h,target=r.target,cohort=r.cohort,clock='native_0910',model='direct75_'+generator+'25',law=len(laws),active=True,issue_ns=int(r.issue_ns),mature_ns=int(r.mature_ns),last_mature_ns=state['latest_mature_ns'],**score(law,float(r.actual),h)));laws.append(law)
        members.append(dict(day=day,origin_index=i,weekly=5 in hcases,monthly=21 in hcases))
        if (count+1)%50==0:print('Recursive primary generation',count+1,'/',len(origins),flush=True)
    write('primary/cases.csv.gz',pd.DataFrame(rows));store('primary/laws.npz',laws)
    write('paths/cases.csv.gz',pd.DataFrame(paths));write('primary/joint-marginals.csv.gz',pd.DataFrame(marginals));write('primary/segments.csv.gz',pd.DataFrame(segments))
    write('paths/index.csv',pd.DataFrame(members))
    for name in SAVED:np.savez_compressed(OUT/f'paths/joint-{name}.npz',days=np.array(origins),ohlc_log_relative=np.stack(retained[name]))
    with gzip.open(OUT/'paths/recipes.json.gz','wt',encoding='utf-8') as output:json.dump(recipes,output)
    save('paths/contract.json',dict(created_at_utc=now(),primary_draws=1024,full_saved_generators=SAVED,models=len(SPECS),origins=len(origins),endpoint_laws=len(rows),
        exact_reconstruction='Every remaining joint law has deterministic float32 OHLC support reconstructed by simulate() from retained preparation.joblib,seed,origin,n and immutable daily source database. Per-law path_sha256 verifies full support, not only endpoint moments.',
        paths='Cumulative log OHLC, each close uses exp(sum simulated daily log returns)-1. Same generated21-session support supplies weekly prefix and monthly endpoint. Historical daily candle gap/excursion residuals are training-only and intrabar ordering is unclaimed.',
        parameter_uncertainty='16 block-refit coefficient states,5-session blocks,held fixed per entire simulated path; no independently redrawn coefficient each session.',
        exogenous='Four external-state VAR residuals paired with return residuals. Other future GIFT/global/corporate releases are held/excluded, never replaced with actual future observations.'))
    print('Completed',len(rows),'original-horizon laws and coherent prefix/segment/path comparisons.',flush=True)

if __name__=='__main__':main()
