"""Auxiliary directional/risk lifetimes and explicitly separate session conventions."""
from .common import *
from .data import daily,features,parents
from .fit import *
from scipy.special import ndtr
import gzip

SIGNALS={'gap':['gap_z'],'GIFT':['gift_z'],'global':['global_d1'],'breadth':['breadth'],'sector':['sector'],'trend':['trend_z'],'reversal':['reversal_z'],'prefix_risk':['log_rv_ratio'],'IV':['iv']}
BASE=['prior_daily_return','prior5','trailing_sigma']

def band_specs():
    r=[]
    for h in HORIZONS:
        r.append((h,'cumulative',0,h))
        if h>1:r.append((h,'excluding_first',1,h))
        r.append((h,'full_future_sessions',1,h+1))
    for a,b in [(0,1),(1,2),(2,3),(3,5),(5,10),(10,15),(15,21)]:r.append((b,'incremental_band',a,b))
    return r

def main():
    if (OUT/'lifetimes/cases.csv.gz').exists():raise RuntimeError('Preserve lifetime outputs')
    m=daily();n=len(m);r=m.daily_log.to_numpy();rows=[];states=[];gaprows=[]
    pops={h:parents(h)[0].set_index('day') for h in [5,21]}
    for clock in ['preauction_0855','1020']:
        f=features(clock).reindex(m.index);f['gift_z']=f.GIFT/f.trailing_sigma
        valid=f.available.fillna(False).to_numpy(bool)
        for h,kind,a,b in band_specs():
            y=np.full(n,np.nan);v=np.full(n,np.nan)
            for i in range(1,n-b+1):y[i]=r[i+a:i+b].sum();v[i]=252*np.mean(r[i+a:i+b]**2)
            pop=pops[21 if h==21 else 5];eligible=np.array([d in pop.index for d in m.index])&valid&np.isfinite(y)
            for signal,cols in [('baseline',[]),*SIGNALS.items()]:
                if clock=='preauction_0855' and signal in ['gap','trend','reversal','prefix_risk']:continue
                X=f[BASE+cols].to_numpy();ym=(y>0).astype(float);logv=np.log(np.maximum(v,1e-10))
                for i in np.flatnonzero(eligible):
                    # Outcomes of origin j mature on j+b-1, at18:00; hence strictly before current day.
                    tr=np.arange(max(42,i-b-251),i-b+1);tr=tr[np.isfinite(y[tr])&valid[tr]]
                    if len(tr)<40:continue
                    A,q,tf=transform(X[tr],X[i]);freq=(ym[tr].sum()+10)/(len(tr)+20)
                    off=np.full(len(tr),logit(freq));bc=logistic(A,ym[tr],off);p=float(expit(logit(freq)+q@bc))
                    br=linear(A,y[tr]);mean=float(q@br)
                    bv=linear(A,logv[tr]);res=logv[tr]-A@bv;pv=float(np.exp(np.clip(q@bv+.5*np.var(res),-20,5)));ratio=v[i]/pv
                    idx=len(states);states.append(dict(day=m.index[i],horizon=h,clock=clock,kind=kind,signal=signal,start=a,stop=b,train=tr,transform=tf,sign_parameters=bc,sign_offset=float(logit(freq)),return_parameters=br,variance_parameters=bv,residual_variance=float(np.var(res))))
                    rows.append(dict(day=m.index[i],horizon=h,clock=clock,kind=kind,start=a,stop=b,cohort=pop.loc[m.index[i],'cohort'],signal=signal,n_train=len(tr),state=idx,actual_return=float(y[i]),mean=mean,actual_up=int(ym[i]),p=p,brier=(p-ym[i])**2,log_loss=float(-np.log(np.clip(p if ym[i] else 1-p,1e-5,1))),return_mse=(mean-y[i])**2,forecast_variance=pv,actual_variance=float(v[i]),qlike=ratio-np.log(ratio)-1))
            print('Lifetime auxiliary',clock,h,kind,flush=True)
    # Opening/continuation outcomes at four authentic clocks; signal available only after its completed cutoff.
    segments=read_csv(OUT/'database/opening-segments.csv').set_index('day')
    for clock in LATE:
        f=features(clock).reindex(m.index);valid=f.available.fillna(False).to_numpy(bool)
        for target_kind in ['remaining_regular','next_overnight','next_full_session']:
            if target_kind=='remaining_regular':y=np.log(m.close.to_numpy()/f.mark.to_numpy());end_shift=0
            elif target_kind=='next_overnight':y=segments.overnight_next.to_numpy();end_shift=1
            else:y=np.r_[r[1:],np.nan];end_shift=1
            for signal in ['gap','first5','first15','first30','first60']:
                signalval=segments[signal].to_numpy();available=valid.copy()
                if signal!='gap':available &= segments[signal+'_available_ns'].to_numpy()<=f.decision_ns.to_numpy()
                X=np.c_[f[BASE].to_numpy(),signalval]
                for i in range(100,n-end_shift):
                    day=m.index[i]
                    if day not in pops[5].index or not available[i] or not np.isfinite(y[i]) or not np.isfinite(signalval[i]):continue
                    tr=np.arange(max(42,i-end_shift-252),i-end_shift);tr=tr[available[tr]&np.isfinite(y[tr])&np.isfinite(signalval[tr])]
                    if len(tr)<40:continue
                    A,q,tf=transform(X[tr],X[i]);b=linear(A,y[tr]);mean=float(q@b);A0,q0,_=transform(X[tr,:3],X[i,:3]);b0=linear(A0,y[tr]);base=float(q0@b0)
                    low,high=np.quantile(segments.gap.to_numpy()[tr],[.2,.8]);g=segments.gap.iloc[i];state='large_negative_gap' if g<low else ('large_positive_gap' if g>high else 'normal_gap')
                    agree=int(np.sign(f.global_d1.iloc[i])==np.sign(g)) if np.isfinite(f.global_d1.iloc[i]) else -1
                    gaprows.append(dict(day=day,horizon=1,clock=clock,cohort=pops[5].loc[day,'cohort'],target_kind=target_kind,signal=signal,n_train=len(tr),actual=float(y[i]),forecast=mean,parent=base,mse=(mean-y[i])**2,parent_mse=(base-y[i])**2,state=state,gap_threshold20=low,gap_threshold80=high,global_agreement=agree,signal_value=signalval[i],last_training_day=m.index[tr[-1]],last_training_target=m.index[tr[-1]+end_shift],parameters=json.dumps(clean(b)),transform=json.dumps(clean(tf))))
    write('lifetimes/cases.csv.gz',pd.DataFrame(rows));write('opening/continuation-cases.csv.gz',pd.DataFrame(gaprows))
    with gzip.open(target('lifetimes/fitted-states.json.gz'),'wt',encoding='utf-8') as z:json.dump(clean(states),z,allow_nan=False,separators=(',',':'))
    save('lifetimes/definition.json',dict(auxiliary=True,not_protected_score_population=True,designA='Cumulative origin i...i+h-1 relative previousclose; excludingfirst begins i+1',designB='Exactly h fullfuture sessions i+1...i+h; scoredclose(i)→close(i+h). Clockmark→endpoint additionally reported in coherence module; remainingtoday separate.',bands='Intervals[start,stop) on dailylog returns, no independentdailyclaims',half_life='No fitted half-life parameter; curves may be nonmonotone/unstable',features='One namedsource addition to fixedprice/SD controls; unavailable volume/VWAP and intradaybreadth omitted',risk_metric='QLIKE(actual variance / predicted meanvariance), distinctfromsquare-expected-RVQLIKEofprotectedpathlaws'))
    print('Lifetime cases',len(rows),'opening cases',len(gaprows),flush=True)

if __name__=='__main__':main()
