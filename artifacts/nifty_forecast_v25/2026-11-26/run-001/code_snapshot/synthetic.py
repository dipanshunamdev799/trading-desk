"""Controlled mechanisms, kept strictly separate from real-market evidence."""
from scipy.special import ndtr,ndtri
from .common import *

def lognormal_score(mu,sd,realized):
    sd=max(float(sd),1e-6);gross=1+float(realized);z=(np.log(gross)-mu)/sd
    p=float(ndtr(mu/sd));mean=np.expm1(mu+.5*sd*sd)
    crps=gross*(2*ndtr(z)-1)-2*np.exp(mu+.5*sd*sd)*(ndtr(z-sd)+ndtr(sd/np.sqrt(2))-1)
    lo,hi=np.expm1(mu+sd*ndtri(np.array([.1,.9])))
    q=np.clip(p,EPS,1-EPS)
    return dict(p=p,mean=mean,brier=(p-(realized>0))**2,crps=float(crps),mae=abs(mean-realized),cover80=int(lo<=realized<=hi),width80=hi-lo,
        log_loss=float(-np.log(q if realized>0 else 1-q)),mu_log=float(mu),sd_log=sd,actual=float(realized))

def simulate_environment(kind,seed,n=360):
    rng=np.random.default_rng(seed);x=np.zeros(n);r=np.zeros(n);variance=np.full(n,.008**2);beta=np.full(n,.0015);rho=.95
    if kind in ['null','scale_only','leverage']:beta[:]=0
    if kind=='temporary':rho=.15
    if kind=='break':beta[n//2:]=-.0015
    if kind=='latent_shifts':
        rho=.92
        x[0]=rng.choice([-1,1])
        for i in range(1,n):x[i]=x[i-1]*(1 if rng.random()<.96 else -1)
    else:
        noise=rng.normal(size=n)*np.sqrt(1-rho*rho)
        for i in range(1,n):
            coefficient=(.95 if x[i-1]>=0 else -.5) if kind=='misspecified_transition' else rho
            x[i]=coefficient*x[i-1]+noise[i]
        if kind=='misspecified_transition':rho=np.nan
    for i in range(n):
        if kind in ['scale_only','leverage'] and i:
            variance[i]=.000002+.90*variance[i-1]+(.05+(.08 if kind=='leverage' and r[i-1]<0 else 0))*r[i-1]**2
        r[i]=beta[i]*x[i]+np.sqrt(variance[i])*rng.normal()
    return x,r,variance,beta,rho

def main(repair=False):
    if (OUT/'synthetic/cases.csv.gz').exists() and not repair:raise RuntimeError('Preserve completed synthetic study')
    names=['null','persistent','temporary','scale_only','leverage','latent_shifts','break','misspecified_transition']
    rows=[];recipes=[]
    for environment in names:
        for rep in range(12):
            seed=SEED+1700+rep+100*names.index(environment);x,r,var,beta,true_rho=simulate_environment(environment,seed)
            for i in range(180,339,3):
                start=max(0,i-126);xx=x[start:i];yy=r[start:i]
                bhat=float(xx@yy/(xx@xx+25));sigma=float(np.sqrt(np.mean((yy-bhat*xx)**2)))
                phi=float(np.clip(x[start:i-1]@x[start+1:i]/(x[start:i-1]@x[start:i-1]+5),-.98,.98))
                state_sd=float(np.std(x[start+1:i]-phi*x[start:i-1]))
                for h in [5,21]:
                    tr=np.arange(max(0,i-126),i-h+1);target=np.array([r[j:j+h].sum() for j in tr])
                    direct_beta=float(x[tr]@target/(x[tr]@x[tr]+25));direct_sd=float(np.std(target-direct_beta*x[tr]))
                    actual=float(np.expm1(r[i:i+h].sum()))
                    for model,ph in [('iterated_fitted',phi),('iterated_hold',1.),('iterated_wrong',-.75)]:
                        powers=ph**np.arange(h);mu=bhat*x[i]*powers.sum()
                        exposure=np.array([(ph**np.arange(h-k)).sum() for k in range(1,h)])
                        sd=np.sqrt(h*sigma*sigma+bhat*bhat*state_sd*state_sd*(exposure@exposure))
                        rows.append(dict(environment=environment,replicate=rep,origin=i,horizon=h,model=model,estimated_beta=bhat,true_beta=float(beta[i]),
                            estimated_persistence=ph,true_persistence=true_rho,beta_error=(bhat-beta[i])**2,**lognormal_score(mu,sd,actual)))
                    for model,mu,sd in [('direct_horizon',direct_beta*x[i],direct_sd),('zero_drift',0.,sigma*np.sqrt(h))]:
                        denominator=float(np.sum(true_rho**np.arange(h))) if np.isfinite(true_rho) else np.nan
                        estimated=direct_beta/denominator if model=='direct_horizon' else 0.
                        target=float(np.sum(beta[i:i+h]*true_rho**np.arange(h))/denominator) if np.isfinite(true_rho) else np.nan
                        rows.append(dict(environment=environment,replicate=rep,origin=i,horizon=h,model=model,estimated_beta=estimated,true_beta=target,
                            estimated_persistence=0.,true_persistence=true_rho,beta_error=(estimated-target)**2,**lognormal_score(mu,sd,actual)))
            recipes.append(dict(environment=environment,replicate=rep,seed=seed,observations=len(r)))
        print('Synthetic environment completed:',environment,flush=True)
    f=pd.DataFrame(rows);write('synthetic/cases.csv.gz',f)
    write('synthetic/summary.csv',f.groupby(['environment','horizon','model'],as_index=False).agg(n=('origin','size'),brier=('brier','mean'),crps=('crps','mean'),coverage80=('cover80','mean'),width80=('width80','mean'),beta_mse=('beta_error','mean')))
    save('synthetic/recipes.json',dict(created_at_utc=now(),recipes=recipes,law='Each row stores the complete analytical lognormal return law mu_log,sd_log; Gaussian simulated-return sum approximation. Persistent beta held fixed within each fitted path; no future observed x inserted.',
        limitations='Twelve synthetic replications per environment. Latent-shift,break,leverage and threshold-transition environments deliberately violate the fitted Gaussian AR approximation. Direct horizon slope is normalized by sum(phi**k,k=0..h-1), the corresponding conditional-mean exposure; recovery targets use the exposure-weighted true beta. These results are separate from actual market evidence.'))

if __name__=='__main__':
    import sys
    main('--recorded-repair' in sys.argv)
