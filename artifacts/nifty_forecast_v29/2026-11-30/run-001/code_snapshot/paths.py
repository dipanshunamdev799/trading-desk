"""Common Gaussian OHLC scenarios updated by authentic buffered prefixes.

The bridge is a fixed transparent prototype, not a fitted posterior or a new
EGARCH likelihood. It keeps future simulated innovations/donors unchanged.
"""
from .common import *
from .data import daily,features,parents
import copy,joblib
from research.nifty_forecast_v25 import generate as old
from research.nifty_forecast_v27.forensics import center_mu,normal_filter,NORMAL_ABS
from research.nifty_forecast_v27.lab import case_frame,score_rv
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import score

def bridge(path,mark,high,low,opening,fraction):
    p=path.astype(float).copy();scale=np.sqrt(max(1-fraction,1e-6));tail=scale*path[:,0,:].astype(float)
    end=mark+tail[:,3]
    p[:,0,0]=opening;p[:,0,3]=end
    p[:,0,1]=np.maximum.reduce([np.full(len(p),high),mark+tail[:,1],end,np.full(len(p),opening)])
    p[:,0,2]=np.minimum.reduce([np.full(len(p),low),mark+tail[:,2],end,np.full(len(p),opening)])
    shift=end-path[:,0,3];p[:,1:]+=shift[:,None,None]
    return p

def main():
    if (OUT/'risk/cases.csv.gz').exists():raise RuntimeError('Preserve path outputs')
    frame=joblib.load(V26/'database/preparation.joblib')['frame'];states=joblib.load(V25/'models/preparation.joblib')['states'];m=daily()
    fits=json.loads((V26/'transitions/gaussian-monthly-fits.json').read_text());recipes={(r['day'],r['model']):r['path_sha256'] for r in json.loads((V26/'transitions/path-recipes.json').read_text())}
    old.SPECS['V29_Gaussian']=('zero','egarch','normal','hold')
    clockf={c:features(c) for c in ['preauction_0855',*LATE]};pops={h:parents(h)[0].set_index('day') for h in [5,21]};cfs={h:case_frame(h).set_index('day') for h in [5,21]}
    # Same sampling convention as prefix variance: first minute open followed by minute closes.
    zz=np.load(V26/'database/intraday-minute-quotes.npz');total={}
    for day in m.index:
        ii=np.flatnonzero((zz['days']==day)&zz['eligible']&~zz['conflicting']);ii=ii[np.argsort(zz['start_utc_ns'][ii])];q=zz['ohlc'][ii]
        if len(q):rr=np.diff(np.log(np.r_[q[0,0],q[:,3]]));total[day]=rr@rr
    rows=[];statesout=[];keys=[];rvlaws=[];coherence=[];designb=[];revs=[];hashes=[];paths=[];pathindex=[];checks=[]
    days=sorted(set(pops[5].index)|set(pops[21].index));r=frame.daily_log.to_numpy()
    for num,day in enumerate(days):
        i=frame.index.get_loc(day);fit=fits[day[:7]];G=fit['parameters'];gv=float(normal_filter(100*r[int(fit['training'][0]):i],G,G['initial'])[-1])/1e4
        st=copy.deepcopy(states[i]);st['process']['egarch']=dict(mu=center_mu(G,NORMAL_ABS),beta=G['beta'],alpha=G['alpha'],leverage=G['leverage'],next_variance=gv)
        base,rec=old.simulate(st,frame,i,'V29_Gaussian',random=old.common_random(i,1024));assert rec['path_sha256']==recipes[(day,'Gaussian_EGARCH')]
        previous=base;previous_clock='preauction_0855';original_score={}
        for clock in ['preauction_0855',*LATE]:
            f=clockf[clock].loc[day]
            if not f.available:continue
            fraction=0.;model='Gaussian_no_update';known=float(f.known_move)
            if clock in LATE:
                # Causal clock-seasonality normalizer: prior60 eligible same-clock complete sessions only.
                cf=clockf[clock];history=cf[(cf.index<day)&cf.available].tail(60)
                ratios=np.array([q.prefix_rv/total[d] for d,q in history.iterrows() if d in total and total[d]>0])
                if len(ratios)<40:p=base;model='prefix_bridge_parent_fallback'
                else:
                    fraction=float(np.clip(np.median(ratios),.001,.999))
                    p=bridge(base,known,np.log(f.prefix_high/f.previous_close),np.log(f.prefix_low/f.previous_close),np.log(f.official_open/f.previous_close),fraction);model='prefix_bridge'
            else:p=base
            assert np.all(p[:,:,1]>=np.maximum(p[:,:,0],p[:,:,3])-1e-7) and np.all(p[:,:,2]<=np.minimum(p[:,:,0],p[:,:,3])+1e-7)
            phash=hashlib.sha256(np.ascontiguousarray(p).tobytes()).hexdigest();hashes.append(dict(day=day,clock=clock,path_sha256=phash,parent_path_sha256=rec['path_sha256']))
            # Store one common path panel per origin+clock; horizons are slices of exactly this object.
            pathindex.append(dict(day=day,clock=clock,path_id=len(paths)));paths.append(p)
            statesout.append(dict(day=day,clock=clock,model=model,gaussian_state=gv,fraction=fraction,mark_log=known,history_last_day=history.index[-1] if clock in LATE and len(history) else None,history_n=len(ratios) if clock in LATE else 0,decision_ns=int(f.decision_ns),latest_bar_ns=int(f.last_bar_close_ns),reference=float(f.previous_close),mark=float(f.mark)))
            returns=np.diff(np.c_[np.zeros(len(p)),p[:,:,3]],axis=1);base_returns=np.diff(np.c_[np.zeros(len(base)),base[:,:,3]],axis=1)
            for h in HORIZONS:
                if i+h>len(frame):continue
                terminal=np.expm1(p[:,h-1,3]);law=Law.build(terminal);y=float(np.expm1(r[i:i+h].sum()));sc=score(law,y,h)
                vol=float(np.mean(np.sum(returns[:,:h]**2,axis=1)));bands=np.array([np.mean(returns[:,k]**2) for k in range(h)])
                coherence.append(dict(day=day,horizon=h,clock=clock,model=model,mean_price=float(np.mean(1+terminal)),mean_log=float(np.mean(p[:,h-1,3])),expected_sum_variance=vol,variance_additivity_error=abs(vol-bands.sum()),p_up=sc['p'],brier=sc['brier'],crps=sc['crps'],same_sign_vs5=float(np.mean((p[:,h-1,3]>0)==(p[:,4,3]>0))),same_sign_vs21=float(np.mean((p[:,h-1,3]>0)==(p[:,20,3]>0))),rv_mean=float(np.mean(np.sqrt(252*np.mean(returns[:,:h]**2,axis=1))))))
                if h not in [5,21] or day not in pops[h].index:continue
                c=cfs[h].loc[day];actual=old.actual_path(frame,i,h);a=float(c.actual_cc);rv=np.sqrt(252*np.mean(returns[:,:h]**2,axis=1));base_rv=np.sqrt(252*np.mean(base_returns[:,:h]**2,axis=1))
                for name,path,support in [(model,p,rv),('Gaussian_no_update',base,base_rv)] if clock in LATE else [(model,p,rv)]:
                    risk=old.risk_score(path[:,:h],actual,h,c.anchor);end=score(Law.build(np.expm1(path[:,h-1,3])),y,h)
                    sr=score_rv(support,None,a,c.anchor,c.cut);key=f'{day}|{h}|{clock}|{name}';keys.append(key);rvlaws.append(support)
                    rows.append(dict(day=day,horizon=h,clock=clock,cohort=c.cohort,model=name,rv_law=len(keys)-1,**(risk|sr),endpoint_p=end['p'],endpoint_brier=end['brier'],endpoint_crps=end['crps']))
                    if name=='Gaussian_no_update':original_score[h]=sr
                psupport=np.sqrt(252*np.mean(np.diff(np.c_[np.zeros(len(previous)),previous[:,:h,3]],axis=1)**2,axis=1))
                oldsr=score_rv(psupport,None,a,c.anchor,c.cut);newsr=score_rv(rv,None,a,c.anchor,c.cut)
                if clock in LATE:revs.append(dict(day=day,horizon=h,clock=clock,previous_clock=previous_clock,cohort=c.cohort,delta_mean=newsr['rv_mean']-oldsr['rv_mean'],delta_width=newsr['rv_width80']-oldsr['rv_width80'],delta_expansion=newsr['expand25_p']-oldsr['expand25_p'],crps_gain=oldsr['rv_crps']-newsr['rv_crps'],qlike_gain=oldsr['variance_qlike']-newsr['variance_qlike']))
            # Remaining-current-session law is a different target, never a standard1-session forecast.
            remaining=Law.build(np.expm1(p[:,0,3]-known));actual_remaining=float(m.close.loc[day]/f.mark-1)
            designb.append(dict(day=day,horizon=0,clock=clock,kind='remaining_current_session',**score(remaining,actual_remaining,1)))
            previous=p;previous_clock=clock
        checks.append(dict(day=day,exact_gaussian_hash=True))
        if (num+1)%40==0:print('Common scenario origins',num+1,'/',len(days),flush=True)
    write('risk/cases.csv.gz',pd.DataFrame(rows));write('risk/origin-states.csv',pd.DataFrame(statesout));write('risk/revision-cases.csv',pd.DataFrame(revs));write('coherence/cases.csv.gz',pd.DataFrame(coherence));write('coherence/remaining-session-cases.csv',pd.DataFrame(designb));write('risk/path-hashes.csv',pd.DataFrame(hashes));write('risk/path-index.csv',pd.DataFrame(pathindex))
    np.savez_compressed(target('risk/rv-laws.npz'),keys=np.array(keys),values=np.array(rvlaws))
    # Float64 support is retained for exact replay, not regenerated from rounded CSV states.
    np.savez_compressed(target('risk/common-paths.npz'),values=np.array(paths))
    save('risk/receipt.json',dict(origins=len(days),exact_gaussian_path_hashes=len(checks),draws=1024,clocks=['08:55','09:25','10:20','12:30','15:00'],paths=len(paths),bridge='Firstclose=observedmark+sqrt(1-pastmedianRVfraction)*oldfirstclose; suffix high/low union with knownprefix; futuredailyincrements unchanged. Sameweights/scenarioIDsallhorizons.',limitation='FixedGaussianbridgeprototype, not exact EGARCHposterior. Intradaymicrostructure/jointfuturemacro notestimated. ExistingV17suffixconditioning isknownprior.',coherence='Commonjointscenario law forAonly. AuxiliaryDesignBindependentmarginalregressions are nevercombinedintothisjointlaw.',current_data='Onlyhistorical frozen minute archive used; no forecastissued'))
    print('Risk/clock laws',len(rows),'common paths',len(paths),flush=True)

if __name__=='__main__':main()
