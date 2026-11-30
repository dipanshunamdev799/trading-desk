"""Matched V25 VAR component switches; no predecessor mutation or refitting."""
import numpy as np,hashlib
from research.nifty_forecast_v25.generate import common_random
from research.nifty_forecast_v25.models import apply

ARMS={
 'unchanged_VAR':dict(),
 'zero_location_joint_GJR':dict(location='zero'),
 'fixed_external_state':dict(transition='hold'),
 'mean_reverting_external_state':dict(transition='mean_revert'),
 'randomized_external_transition':dict(transition='random'),
 'independent_state_innovations':dict(pairing='independent'),
 'fitted_location_fixed_volatility':dict(volatility='fixed'),
 'zero_location_fixed_volatility':dict(location='zero',volatility='fixed'),
 'fixed_origin_location_joint_GJR':dict(location='fixed'),
 'zero_location_Student_GJR':dict(location='zero',innovation='student'),
 'fitted_location_Student_independent':dict(innovation='student',pairing='independent'),
 'zero_location_Gaussian_GJR':dict(location='zero',innovation='normal'),
 'symmetric_joint_return':dict(symmetrize=True),
 'fixed_intraday_excursion_scale':dict(excursion='fixed'),
 'no_intraday_excursions':dict(excursion='none'),
 'zero_overnight_gap':dict(gap='zero'),
 'joint_residual_contiguous_blocks':dict(blocks=True),
}

def simulate_ablation(state,frame,i,arm='unchanged_VAR',n=1024,seed=0,random=None,override=None):
    cfg=dict(location='state',transition='estimated',pairing='joint',volatility='dynamic',innovation='joint',excursion='dynamic',gap='observed',blocks=False,symmetrize=False)
    cfg.update(ARMS[arm]);cfg.update(override or {})
    panel=common_random(i,n,seed) if random is None else random;r=frame.daily_log.to_numpy();tr=np.asarray(state['training'],int);ridge=state['ridge']
    varspec=state['process']['gjr'];v=np.full(n,varspec['next_variance']);initial_sd=float(np.sqrt(v[0].clip(.0015**2,.08**2)))
    raw=np.repeat(np.asarray(state['feature_row'])[None,:],n,axis=0);history=np.repeat(r[i-21:i][None,:],n,axis=0)
    t=state['transition'];center=np.asarray(t['center']);spread=np.asarray(t['scale']);A=np.asarray(t['A']);eres=np.asarray(t['residuals'])
    z=np.clip((np.where(np.isfinite(raw[:,:4]),raw[:,:4],center)-center)/spread,-4,4)
    ids=np.minimum((panel['donors']*len(tr)).astype(int),len(tr)-1);donors=tr[ids]
    op=frame.open.to_numpy();hi=frame.high.to_numpy();lo=frame.low.to_numpy();sigmas=np.maximum(frame.trailing_sigma.to_numpy(),.002);gaps=frame.overnight_log.to_numpy();cash=frame.regular_log.to_numpy()
    beta=float(np.clip(np.cov(gaps[tr],r[tr],ddof=0)[0,1]/max(np.var(r[tr]),1e-8),-.5,1.5));gap_resid=(gaps-beta*r)/sigmas
    upper=np.maximum(0,np.log(hi/op)-np.maximum(cash,0))/sigmas;lower=np.maximum(0,np.minimum(cash,0)-np.log(lo/op))/sigmas
    extra=np.random.default_rng(panel['seed']+260026);independent=extra.integers(len(eres),size=(n,21));signs=extra.choice([-1.,1.],size=(n,21))
    block_starts=np.arange(max(1,len(eres)-20))
    if cfg['blocks']:
        train=np.asarray(t['training'],int)
        block_starts=np.array([j for j in range(max(0,len(eres)-20)) if np.all(np.diff(train[j:j+21])==1)],int)
        if not len(block_starts):raise ValueError('No fully matured contiguous21-session joint residual block')
        starts=block_starts[np.minimum((panel['uniform'][:,0]*len(block_starts)).astype(int),len(block_starts)-1)]
    path=np.empty((n,21,4));level=np.zeros(n);variance=np.empty((n,21));locations=np.empty((n,21));clipped=0;variance_limits=0
    for k in range(21):
        variance_limits+=int(np.sum((v<.0015**2)|(v>.08**2)));sigma=np.sqrt(v.clip(.0015**2,.08**2));variance[:,k]=sigma*sigma
        if cfg['location']=='zero':mu=np.zeros(n)
        elif cfg['location']=='fixed':mu=np.full(n,state['mu'])
        else:
            if k and cfg['transition']!='hold':raw[:,:4]=z*spread+center
            sd=np.maximum(history.std(axis=1,ddof=1),.002);raw[:,4]=history[:,-1];raw[:,5]=np.log(sd);mu=np.clip(apply(ridge,raw)*sd,-.004,.004)
            if k==0:assert np.max(abs(mu-state['mu']))<1e-13
        locations[:,k]=mu
        joint=np.minimum((panel['uniform'][:,k]*len(eres)).astype(int),len(eres)-1)
        if cfg['blocks']:joint=starts+k
        innovation=eres[joint,0] if cfg['innovation']=='joint' else panel[cfg['innovation']][:,k]
        if cfg['symmetrize']:innovation=innovation*signs[:,k]
        raw_return=mu+sigma*innovation;clipped+=int(np.sum(abs(raw_return)>.5));observed=np.clip(raw_return,-.5,.5)
        gap=np.zeros(n) if cfg['gap']=='zero' else beta*observed+sigma*gap_resid[donors[:,k]]
        opening=level+gap;ending=level+observed
        excursion_sigma=np.full(n,initial_sd) if cfg['excursion']=='fixed' else np.zeros(n) if cfg['excursion']=='none' else sigma
        path[:,k,0]=opening;path[:,k,3]=ending;path[:,k,1]=np.maximum(opening,ending)+excursion_sigma*upper[donors[:,k]];path[:,k,2]=np.minimum(opening,ending)-excursion_sigma*lower[donors[:,k]]
        level=ending;history[:,:-1]=history[:,1:];history[:,-1]=observed
        if cfg['volatility']=='dynamic':
            q=(observed-mu)*100;v=(varspec['omega']+(varspec['alpha']+varspec['gamma']*(q<0))*q*q+varspec['beta']*(v*10000))/10000
        if cfg['transition']=='estimated':z=np.clip(z@A+eres[independent[:,k] if cfg['pairing']=='independent' else joint,1:],-4,4)
        elif cfg['transition']=='mean_revert':z*=.5
        elif cfg['transition']=='random':z=.85*z+np.sqrt(1-.85**2)*panel['random_states'][:,k,:]
    p=path.astype(np.float32)
    return p,dict(arm=arm,configuration=cfg,seed=panel['seed'],draws=n,path_sha256=hashlib.sha256(p.tobytes()).hexdigest(),variance_tape_sha256=hashlib.sha256(variance.tobytes()).hexdigest(),location_tape_sha256=hashlib.sha256(locations.tobytes()).hexdigest(),variance_tape_mean=variance.mean(axis=0).tolist(),location_tape_mean=locations.mean(axis=0).tolist(),location_tape_sd=locations.std(axis=0).tolist(),clipped_daily_returns=clipped,variance_bound_hits=variance_limits,latest_training_maturity=int(state['latest_mature_ns']),training_indices=tr.tolist(),contiguous_residual_starts=block_starts.tolist() if cfg['blocks'] else [])
