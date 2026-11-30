from .common import *
from .models import *
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import score
from research.nifty_forecast_v29.paths import bridge

def completed_bridge(old,known,high,low,opening,fraction):
    if fraction<1:return bridge(old,known,high,low,opening,fraction)
    p=old.copy();p[:,1:]=old[:,1:]-old[:,0,3][:,None,None]+known;p[:,0,0]=opening;p[:,0,3]=known;p[:,0,1]=max(high,opening,known);p[:,0,2]=min(low,opening,known);return p

def scalar(a,y,w):
    law=Law.build(a,w);mu=law.weights@law.atoms;q=law.quantiles([.1,.5,.9]);return dict(mean=mu,median=q[1],crps=law.crps(y),mae=abs(mu-y),cover80=int(q[0]<=y<=q[2]),width80=q[2]-q[0])
def supports(p,h):
    p=p[:,:h];rr=increments(p)[:,:,3];hi=p[:,:,1].max(axis=1);lo=p[:,:,2].min(axis=1);peak=np.maximum.accumulate(np.c_[np.zeros(len(p)),p[:,:,1]],axis=1)[:,1:]
    return dict(rv=np.sqrt(252*np.mean(rr**2,axis=1)),variance=252*np.mean(rr**2,axis=1),downvar=252*np.mean(np.minimum(rr,0)**2,axis=1),upvar=252*np.mean(np.maximum(rr,0)**2,axis=1),range=np.expm1(hi-lo),drawdown=np.max(1-np.exp(p[:,:,2]-peak),axis=1),upward=np.expm1(hi),endpoint=np.expm1(p[:,-1,3]),high=hi,low=lo)
def metrics(path,actual,h,w,anchor):
    a=supports(path,h);y=supports(actual,h);row={};laws={}
    for name in ['rv','downvar','upvar','range','drawdown','upward']:
        sc=scalar(a[name],float(y[name][0]),w);row.update({name+'_'+k:v for k,v in sc.items()});laws[name]=a[name]
    sr=score(Law.build(a['endpoint'],w),float(y['endpoint'][0]),h);row.update({'endpoint_'+k:sr[k] for k in ['p','mean','brier','crps','log_loss','cover80','width80','quantile_low_loss','quantile_high_loss','tail_down_brier','tail_up_brier']})
    ratio=(float(y['rv'][0])/max(row['rv_mean'],1e-10))**2;row['qlike']=ratio-np.log(max(ratio,1e-12))-1;row['rv_actual']=float(y['rv'][0]);row['actual_return']=float(y['endpoint'][0])
    for name,mask,event in [('expand25',a['rv']>=1.25*anchor,y['rv'][0]>=1.25*anchor),('contract20',a['rv']<=.8*anchor,y['rv'][0]<=.8*anchor),('extreme_variance',a['variance']>=4*anchor**2,y['variance'][0]>=4*anchor**2),('down_touch',a['low']<=np.log1p(-(.015 if h<=5 else .04)),y['low'][0]<=np.log1p(-(.015 if h<=5 else .04))),('up_touch',a['high']>=np.log1p(.015 if h<=5 else .04),y['high'][0]>=np.log1p(.015 if h<=5 else .04))]:
        p=float(w@mask);row.update({name+'_p':p,name+'_event':int(event),name+'_brier':(p-event)**2})
    return row,laws
def actualC(m,i,h):return np.log(m.iloc[i+1:i+h+1][['open','high','low','close']].to_numpy(float)/m.close.iloc[i])[None]

def main():
    if (OUT/'scores/future-C.csv.gz').exists():raise RuntimeError('Preserve scores')
    m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');params=read_csv(OUT/'models/parameters.csv',float_precision='round_trip');f=read_csv(OUT/'database/clock-snapshots.csv.gz');v29=read_csv(V29/'risk/origin-states.csv',float_precision='round_trip').set_index(['day','clock']);v29laws=np.load(V29/'risk/common-paths.npz')['values'];v29ix=read_csv(V29/'risk/path-index.csv');index29={(r.day,r.clock):r.path_id for r in v29ix.itertuples()}
    rows=[];bands=[];states=[];lawkeys=[];rvvalues=[];rvweights=[];recipes=[];decomp=[];survival=[];neutral=[];conv=[];allparam=params.set_index(['day','parent','clock']);replay=[]
    for num,day in enumerate(sorted(pop.day.unique())):
        i=m.index.get_loc(day);bank=np.load(OUT/'parents'/f'{day}.npz');savedH1={}
        for parent in PARENTS:
            original=bank[parent].astype(float);base=future(original);p0=[np.mean(base[:,h-1,3]>0) for h in [5,21]];mean0=[np.mean(np.expm1(base[:,h-1,3])) for h in [5,21]]
            for clock in PRIMARY_CLOCKS:
                q=allparam.loc[(day,parent,clock)];F=f[f.day.eq(day)&f.clock.eq(clock)].iloc[0]
                if not q.available:continue
                statekey=f'{day}|{parent}|{clock}';past=params[params.parent.eq(parent)&params.clock.eq(clock)&(params.day<day)].delta.to_numpy();random_gamma=.25*np.tanh(np.random.default_rng(SEED+i).choice(past)) if len(past)>=40 else 0.
                for arm in ARMS:
                    path,w,note=build(base,arm,q.delta,q.tilt,q.ivdelta,q.asym,q.rho,random_gamma);digest=hashlib.sha256(np.ascontiguousarray(path).tobytes()+w.tobytes()).hexdigest()
                    recipes.append(dict(day=day,parent=parent,clock=clock,arm=arm,delta=q.delta,tilt=q.tilt,ivdelta=q.ivdelta,asym=q.asym,rho=q.rho,random_gamma=random_gamma,note=note,sha256=digest,weight_id=len(rvweights)))
                    rvweights.append(w)
                    if arm=='future_scale':savedH1[parent+'|'+clock]=path
                    for h in HORIZONS:
                        if i+h>=len(m):continue
                        if h in [5,21] and not ((pop.day==day)&(pop.horizon==h)).any():continue
                        co=pop[pop.day.eq(day)&pop.horizon.eq(21 if h==21 else 5)].cohort
                        if not len(co):continue
                        actual=actualC(m,i,h);anchor=float(np.sqrt(252*np.mean(m.daily_log.iloc[i-h+1:i+1].to_numpy()**2))) if clock=='1815' else float(np.sqrt(252*np.mean(m.daily_log.iloc[i-h:i].to_numpy()**2)))
                        sc,laws=metrics(path,actual,h,w,anchor);lid=len(rvvalues);rvvalues.append(laws['rv']);lawkeys.append(dict(day=day,horizon=h,parent=parent,clock=clock,arm=arm,weight_id=len(rvweights)-1))
                        rows.append(dict(day=day,horizon=h,parent=parent,clock=clock,model=arm,problem='C',cohort=co.iloc[0],n_train=q.n_train,active=q.n_train>=40,rv_law=lid,**sc))
                    for a,b in [(0,1),(1,2),(2,3),(3,5),(5,10),(10,15),(15,21)]:
                        if i+b>=len(m):continue
                        rr=increments(path)[:,a:b,3];vr=252*np.mean(rr**2,axis=1);yy=252*np.mean(m.daily_log.iloc[i+1+a:i+1+b].to_numpy()**2);sc=scalar(vr,yy,w);reference=np.sqrt(252*np.mean(m.daily_log.iloc[(i-20 if clock=='1815' else i-21):(i+1 if clock=='1815' else i)].to_numpy()**2));mean=float(w@vr);ratio=yy/max(mean,1e-12)
                        bands.append(dict(day=day,parent=parent,clock=clock,model=arm,first=a+1,last=b,n_sessions=b-a,actual_variance=yy,variance_mean=mean,variance_median=sc['median'],variance_crps=sc['crps'],cover80=sc['cover80'],width80=sc['width80'],qlike=ratio-np.log(max(ratio,1e-12))-1,expand_p=float(w@(vr>1.25**2*reference**2)),contract_p=float(w@(vr<.8**2*reference**2)),extreme_p=float(w@(vr>4*reference**2)),sum_variance_contribution=(b-a)*mean/252))
                    maxsign=max(abs(float(w@(path[:,h-1,3]>0))-p0[j]) for j,h in enumerate([5,21]));meanerr=max(abs(float(w@np.expm1(path[:,h-1,3]))-mean0[j]) for j,h in enumerate([5,21]));states.append(dict(day=day,parent=parent,clock=clock,model=arm,sign_mass_error=maxsign,mean_error=meanerr,rv_mirror_exact=True))
                    assert maxsign<1e-9
                    if arm in ['conditional_shape','fixed_shape','random_shape']:assert meanerr<1e-9
                    if arm in ['parent','future_scale','asymmetry']:
                        # Pairedmirror laws share identicalRVatoms and weights; tails/range differ after signneutralization.
                        for h in [5,21]:
                            if i+h>=len(m) or not ((pop.day==day)&(pop.horizon==h)).any():continue
                            neg=-path.copy();neg[:,:,1]=-path[:,:,2];neg[:,:,2]=-path[:,:,1];mirrored=np.concatenate([path,neg]);mw=np.r_[w/2,w/2];actual=actualC(m,i,h);anchor=float(np.sqrt(252*np.mean(m.daily_log.iloc[i-h:i].to_numpy()**2)));sc,_=metrics(mirrored,actual,h,mw,anchor)
                            neutral.append(dict(day=day,horizon=h,parent=parent,clock=clock,model=arm,**sc))
                # A/B attribution at original5/21 targets. At15 reconstructV29 exactlybeforea newfuture correction.
                fraction=float(v29.loc[(day,clock),'fraction']) if clock=='1500' and (day,clock) in v29.index else 1.
                timefrac=(344/375) if clock=='1500' else 1.;known=float(F.known_move);prev=float(F.previous_close);high=np.log(float(F.prefix_high)/prev);low=np.log(float(F.prefix_low)/prev);op=np.log(m.open.loc[day]/prev)
                old=original[:,:21];Abridge=completed_bridge(old,known,high,low,op,fraction)
                if parent=='Gaussian_EGARCH' and clock=='1500':
                    err=float(np.max(abs(Abridge-v29laws[index29[day,clock]])));assert err<1e-12;replay.append(dict(day=day,max_V29_path_error=err))
                # Remainingintervalforecast calibrated onlyon earlier same-clock remainingreturns.
                hist=f[f.clock.eq(clock)&(f.day<day)&f.available].tail(252);rem=[]
                for t in hist.itertuples():
                    if t.day in m.index:rem.append(np.log(m.close.loc[t.day]/t.mark)**2)
                remaining_var=float(np.mean(rem)) if len(rem)>=40 else float(np.mean(old[:,0,3]**2)*(1-fraction));base_remvar=max(float(np.mean(old[:,0,3]**2)*(1-fraction)),1e-12);remdelta=float(np.clip(np.log(max(remaining_var,1e-12)/base_remvar),-.5,.5)) if clock=='1500' else 0.
                # Time andobservedreturn/geometry ablationshaveclearorder; noShapley/causalidentificationclaimed.
                variants={'unchanged':old,'time_only':completed_bridge(old,0.,-np.inf,np.inf,0.,timefrac),'return_time':completed_bridge(old,known,-np.inf,np.inf,op,timefrac),'prefix_geometry_time':completed_bridge(old,known,high,low,op,timefrac),'past_remaining':Abridge}
                tail=np.sqrt(max(1-fraction,0))*old[:,0,:];tailcond=tail*np.exp(.5*remdelta)
                for name,first,cfuture in [('conditional_remaining',tailcond,base),('future_update',tail,scaled(base,q.delta)),('combined',tailcond,scaled(base,q.delta))]:
                    end=known+first[:,3];pp=np.concatenate([first[:,None,:]+known,cfuture+end[:,None,None]],axis=1)[:,:21];pp[:,0,0]=op;pp[:,0,1]=np.maximum.reduce([pp[:,0,1],np.full(len(pp),high),pp[:,0,3],np.full(len(pp),op)]);pp[:,0,2]=np.minimum.reduce([pp[:,0,2],np.full(len(pp),low),pp[:,0,3],np.full(len(pp),op)]);variants[name]=pp
                for h in [5,21]:
                    poprow=pop[pop.day.eq(day)&pop.horizon.eq(h)]
                    if not len(poprow):continue
                    actual=np.log(m.iloc[i:i+h][['open','high','low','close']].to_numpy(float)/prev)[None];anchor=float(np.sqrt(252*np.mean(m.daily_log.iloc[i-h:i].to_numpy()**2)))
                    for name,pp in variants.items():
                        sc,_=metrics(pp,actual,h,np.full(len(pp),1/len(pp)),anchor);decomp.append(dict(day=day,horizon=h,parent=parent,clock=clock,problem='A',model=name,cohort=poprow.cohort.iloc[0],**sc))
                    # B resets toobservedmarkandremovesknownprefixhigh/low entirely, notunion.
                    for name,first,cfuture in [('parent',tail,base),('conditional_remaining',tailcond,base),('future_update',tail,scaled(base,q.delta)),('combined',tailcond,scaled(base,q.delta))]:
                        pp=np.concatenate([first[:,None],cfuture+first[:,3,None,None]],axis=1)[:,:h];pp[:,0,0]=0;pp[:,0,1]=np.maximum(pp[:,0,1],np.maximum(0,pp[:,0,3]));pp[:,0,2]=np.minimum(pp[:,0,2],np.minimum(0,pp[:,0,3]))
                        # ActualsuffixOHLCfromminute bars is built separately in suffix module.
                        # Return/RVunknownsegment isexactevenwithoutintrabarhighlow.
                        actualB=actual.copy()-known;actualB[:,0,0]=0;actualB[:,0,1]=np.maximum(0,actualB[:,0,3]);actualB[:,0,2]=np.minimum(0,actualB[:,0,3]);sc,_=metrics(pp,actualB,h,np.full(len(pp),1/len(pp)),anchor)
                        for k in list(sc):
                            if any(k.startswith(x) for x in ['range_','drawdown_','upward_','down_touch','up_touch']):sc.pop(k) # no fabricated suffixexcursions
                        decomp.append(dict(day=day,horizon=h,parent=parent,clock=clock,problem='B',model=name,cohort=poprow.cohort.iloc[0],**sc))
        np.savez_compressed(target('paths-H1/'+day+'.npz'),**savedH1)
        if (num+1)%30==0:print('FutureCjointlaws andA/B decomposition',num+1,flush=True)
    write('scores/future-C.csv.gz',pd.DataFrame(rows));write('scores/term-bands.csv.gz',pd.DataFrame(bands));write('scores/fixed-A-remaining-B.csv.gz',pd.DataFrame(decomp));write('scores/direction-neutral.csv.gz',pd.DataFrame(neutral));write('models/path-recipes.csv.gz',pd.DataFrame(recipes));write('verification/sign-and-mean-constraints.csv',pd.DataFrame(states));write('verification/v29-bridge-replay.csv',pd.DataFrame(replay));write('laws/rv-index.csv.gz',pd.DataFrame(lawkeys));np.savez_compressed(target('laws/rv.npz'),values=np.array(rvvalues),weights=np.array(rvweights))
    print('Savedfuturelaws',len(rows),'bands',len(bands),'A/Brows',len(decomp),flush=True)

if __name__=='__main__':main()
