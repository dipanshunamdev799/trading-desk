from .common import *
from research.nifty_forecast_v29.fit import transform,linear
from scipy.special import logsumexp

PRIMARY_CLOCKS=['1500','1815']
ARMS=['parent','future_scale','term_tilt','first_only','fixed_decay','past_decay','implied_realized','asymmetry','conditional_shape','fixed_shape','random_shape']
PARENTS=['Gaussian_EGARCH','raw_IV']

def future(path):return path[:,1:22].astype(float)-path[:,0,3].astype(float)[:,None,None]
def increments(path):return path.astype(float)-np.c_[np.zeros(len(path)),path[:,:-1,3]][:,:,None]
def accumulate(inc):return inc+np.c_[np.zeros(len(inc)),np.cumsum(inc[:,:-1,3],axis=1)][:,:,None]
def scaled(path,delta,rho=1.,tilt=0.,asym=0.):
    inc=increments(path);k=np.arange(path.shape[1]);mult=np.exp(.5*delta*rho**k+.5*tilt*(1-2*k/20))
    sign=np.where(inc[:,:,3]<0,1,-1);inc*=mult[None,:,None]*np.exp(asym*sign)[:,:,None]
    return accumulate(inc)
def weights_for_signs(base,path):
    old=(base[:,4,3]>0).astype(int)+2*(base[:,20,3]>0);new=(path[:,4,3]>0).astype(int)+2*(path[:,20,3]>0);w=np.zeros(len(path))
    for cell in range(4):
        mass=np.mean(old==cell);n=np.sum(new==cell)
        if mass>1e-12 and n==0:return base,np.full(len(base),1/len(base)),'missing jointsign support; exactparentfallback'
        if n:w[new==cell]=mass/n
    return path,w,'parentjoint5/21signmasspreserved'
def shape_weights(base,gamma):
    ret=np.expm1(base[:,[4,20],3]);s=np.maximum(ret.std(axis=0),.001);F=np.c_[(ret>0).astype(float),ret/s];target=F.mean(axis=0)
    stat=np.clip(abs(base[:,20,3])/max(np.std(base[:,20,3]),.001),0,4)**2;logw=gamma*(stat-stat.mean());b=np.zeros(4)
    for _ in range(80):
        a=logw+F@b;w=np.exp(a-logsumexp(a));g=w@F-target
        if np.max(abs(g))<1e-12:break
        z=F-w@F;H=(z*w[:,None]).T@z+np.eye(4)*1e-12;step=np.linalg.solve(H,g);old=logsumexp(a)-b@target;t=1.
        while t>1e-8:
            bb=b-t*step;loss=logsumexp(logw+F@bb)-bb@target
            if loss<=old+1e-14:break
            t*=.5
        b=bb
    assert np.max(abs(w@F-target))<1e-9
    return w,float(np.max(abs(w@F-target)))
def build(base,arm,delta,tilt,ivdelta,asym,rho,random_gamma=0.):
    w=np.full(len(base),1/len(base));note='unchanged'
    if arm=='parent':return base,w,note
    if arm in ['conditional_shape','fixed_shape','random_shape']:
        gamma=.25*np.tanh(delta) if arm=='conditional_shape' else (.25 if arm=='fixed_shape' else random_gamma)
        w,error=shape_weights(base,gamma);return base,w,f'mean/sign entropy constraints error={error}'
    args={'future_scale':(delta,1,0,0),'term_tilt':(delta,1,tilt,0),'first_only':(delta,0,0,0),'fixed_decay':(delta,.5,0,0),'past_decay':(delta,rho,0,0),'implied_realized':(ivdelta,1,0,0),'asymmetry':(0,1,0,.15*np.tanh(asym))}[arm]
    path=scaled(base,*args)
    if arm not in ['future_scale','implied_realized']:path,w,note=weights_for_signs(base,path)
    return path,w,note

def prepare():
    if (OUT/'models/fit-designs.npz').exists():raise RuntimeError('Preserve model designs')
    m=read_csv(OUT/'database/daily.csv',index_col=0);f=read_csv(OUT/'database/clock-snapshots.csv.gz');pop=read_csv(OUT/'database/original-populations.csv');days=sorted(pop.day.unique());n=len(days);positions={d:i for i,d in enumerate(m.index)}
    arrays={};metadata=[];fits=[]
    r=m.daily_log.to_numpy();hf=read_csv(OUT/'database/hf-measures.csv',index_col=0)
    for parent in PARENTS:
        moments=np.empty((n,4));firstvar=np.empty(n)
        for j,d in enumerate(days):
            path=future(np.load(OUT/'parents'/f'{d}.npz')[parent]);rr=increments(path)[:,:,3];firstvar[j]=np.mean(rr[:,0]**2);moments[j]=[np.mean(rr[:,:5]**2),np.mean(rr[:,:21]**2),np.mean(rr[:,5:21]**2),np.log((np.mean(np.minimum(rr,0)**2)+1e-8)/(np.mean(np.maximum(rr,0)**2)+1e-8))]
        for clock in PRIMARY_CLOCKS:
            F=f[f.clock.eq(clock)].set_index('day').reindex(days);valid=F.available.fillna(False).to_numpy(bool);X=np.c_[F.log_rv_ratio,F.known_move**2/np.maximum(F.trailing_sigma**2,1e-6),(F.known_move<0).astype(float)];IV=np.c_[np.log(np.maximum(F.iv,1e-5)**2/252/firstvar),m.iv_term.reindex(days),m.iv_skew.reindex(days)]
            targets=np.full((n,4),np.nan);end=np.full((n,4),0,np.int64);rho=np.zeros(n)
            for j,d in enumerate(days):
                i=positions[d];hist=np.log(np.maximum(m.intraday_rv_1.iloc[max(1,i-60):i].to_numpy()**2,1e-10));rho[j]=np.clip(np.cov(hist[1:],hist[:-1],ddof=0)[0,1]/max(np.var(hist[:-1]),1e-8),0,.9) if len(hist)>=40 else .5
                for k,h in [(0,5),(1,21),(2,5),(3,21)]:
                    if i+h>=len(m):continue
                    rr=r[i+1:i+h+1];end[j,k]=stamp(m.index[i+h],'18:00')
                    if k in [0,2]:targets[j,k]=np.log(max(np.mean(rr**2),1e-10)/moments[j,0])
                    elif k==1:targets[j,k]=np.log(max(np.mean(rr[:5]**2),1e-10)/max(np.mean(rr[5:]**2),1e-10))-np.log(moments[j,0]/moments[j,2])
                    else:targets[j,k]=np.log((np.mean(np.minimum(rr,0)**2)+1e-8)/(np.mean(np.maximum(rr,0)**2)+1e-8))-moments[j,3]
            preds=np.zeros((n,4));counts=np.zeros((n,4),int)
            for k in range(4):
                xx=IV if k==2 else X
                for j,d in enumerate(days):
                    tr=np.flatnonzero(valid&np.isfinite(targets[:,k])&(end[:,k]<int(F.decision_ns.iloc[j]))&(np.array(days)<d))[-252:];counts[j,k]=len(tr)
                    if len(tr)<40 or not valid[j]:continue
                    A,q,tf=transform(xx[tr],xx[j]);b=linear(A,targets[tr,k],125);value=float(.5*q@b);preds[j,k]=np.clip(value,-.35 if k==1 else -.5,.35 if k==1 else .5)
                    fits.append(dict(parent=parent,clock=clock,day=d,target=k,training_days=np.array(days)[tr],last_mature_ns=int(end[tr,k].max()),parameters=b,transform=tf,output=preds[j,k]))
            key=parent+'|'+clock
            for name,a in [('features',X),('implied',IV),('targets',targets),('maturity',end),('decision',F.decision_ns.to_numpy(np.int64)),('valid',valid),('predictions',preds),('counts',counts),('rho',rho)]:arrays[key+'|'+name]=a
            for j,d in enumerate(days):metadata.append(dict(day=d,parent=parent,clock=clock,delta=preds[j,0],tilt=preds[j,1],ivdelta=preds[j,2],asym=preds[j,3],rho=rho[j],n_train=int(counts[j,0]),n_tilt=int(counts[j,1]),n_asym=int(counts[j,3]),available=valid[j]))
    arrays['days']=np.array(days);np.savez_compressed(target('models/fit-designs.npz'),**arrays);write('models/parameters.csv',pd.DataFrame(metadata));save('models/fitted-states.json',fits)
    print('Bounded protected-parent heads fitted',len(fits),flush=True)

if __name__=='__main__':prepare()
