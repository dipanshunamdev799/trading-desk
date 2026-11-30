"""Innovation diagnostics, causal session heads and state/parameter stability."""
import sqlite3,joblib
from scipy.stats import norm
from .common import *
from .database import load,FIELDS
from .models import ridge_fit,apply
from .laws import Law,score,store,load as loadbook,piece

def main():
    f=load();prep=joblib.load(OUT/'models/preparation.joblib');states=prep['states'];r=f.daily_log.to_numpy();n=len(f)
    pre=pd.read_csv(OUT/'database/prequential-innovations.csv').set_index('origin_index').reindex(np.arange(n))
    eps=pre.standardized_log_innovation.to_numpy();arithmetic=pre.innovation.to_numpy()
    fields=f[FIELDS].to_numpy();acf=[];stability=[];state_rows=[];innov_rows=[]
    for name,values in [('daily_log_return',r),('standardized_prequential_innovation',eps),('absolute_innovation',abs(eps)),('squared_innovation',eps**2),('overnight_log',f.overnight_log.to_numpy()),('regular_log',f.regular_log.to_numpy())]:
        for label,mask in [('all',np.ones(n,bool)),('first_half',np.arange(n)<n//2),('second_half',np.arange(n)>=n//2)]:
            for lag in [1,3,5,10,21]:
                ok=mask[lag:]&mask[:-lag]&np.isfinite(values[lag:])&np.isfinite(values[:-lag])
                rho=float(np.corrcoef(values[lag:][ok],values[:-lag][ok])[0,1]) if ok.sum()>10 else np.nan
                acf.append(dict(series=name,scope=label,lag_sessions=lag,n_pairs=int(ok.sum()),correlation=rho,classification='descriptive; no iid significance claim'))
    for i,s in states.items():
        for h,head in s['heads'].items():
            m=head['model'];b=m['beta'];tr=np.asarray(head['training'],int)
            distinct=np.unique(tr);disjoint=int(np.ceil(len(distinct)/(h if isinstance(h,int) else 21)))
            for k,value in enumerate(b):
                feature='intercept' if k==0 else FIELDS[m['indices'][k-1]]
                stability.append(dict(day=f.index[i],training_horizon=str(h),feature=feature,beta=float(value),training_labels=len(tr),distinct_training_dates=len(distinct),nominal_disjoint_scale=disjoint,
                    training_weights_sum=float(np.sum(head.get('training_weights',np.ones(len(tr)))))))
        if i+1<n:
            t=s['transition'];center=t['center'];scale=t['scale'];current=np.clip((np.where(np.isfinite(fields[i,:4]),fields[i,:4],center)-center)/scale,-4,4)
            observed=(fields[i+1,:4]-center)/scale
            for method,pred in [('persistence',current),('training_mean',np.zeros(4)),('estimated_VAR',current@t['A']),('reversed_VAR',-current@t['A'])]:
                for j in range(4):
                    if np.isfinite(observed[j]):state_rows.append(dict(day=f.index[i],next_day=f.index[i+1],method=method,field=FIELDS[j],squared_error=float((pred[j]-observed[j])**2),absolute_error=float(abs(pred[j]-observed[j])),prediction=float(pred[j]),actual=float(observed[j])))
        tr=np.flatnonzero((np.arange(n)<i)&np.isfinite(eps))[-252:]
        if len(tr)<60:continue
        x=np.c_[pd.Series(eps).shift(),pd.Series(abs(eps)).shift(),pd.Series(eps).shift().rolling(5).mean(),fields[:,:3]]
        for target,y in [('absolute_innovation',abs(eps)),('squared_innovation',eps**2)]:
            model=ridge_fit(x[tr],y[tr]);pred=max(.05,float(apply(model,x[i])))
            baseline=float(np.mean(y[tr]));actual=float(y[i])
            for method,value in [('past_mean',baseline),('regularized_prediction',pred)]:
                ratio=max(actual,1e-8)/max(value,1e-8)
                innov_rows.append(dict(day=f.index[i],target=target,model=method,prediction=value,actual=actual,mae=abs(value-actual),square=(value-actual)**2,
                    qlike=ratio-np.log(ratio)-1 if target=='squared_innovation' else np.nan,n_train=len(tr)))
    write('daily/serial-structure.csv',pd.DataFrame(acf));write('models/coefficient-stability.csv.gz',pd.DataFrame(stability));write('models/state-forecast-cases.csv.gz',pd.DataFrame(state_rows));write('daily/innovation-magnitude-cases.csv.gz',pd.DataFrame(innov_rows))
    # Exact continuous component outcomes; clocks and targets stay separate.
    extra=f[['gift_proxy','expected_gap','foreign_sd']].to_numpy(float);x=np.c_[fields,extra]
    out=[];laws=[];grid=norm.ppf((np.arange(513)+.5)/513)
    for i,s in states.items():
        tr=np.asarray(s['training'],int);sigma0=f.trailing_sigma.to_numpy()
        gap=f.overnight_log.to_numpy();regular=f.regular_log.to_numpy();gapmodel=ridge_fit(x[tr],gap[tr]/sigma0[tr])
        gap_mu=float(apply(gapmodel,x[i])*s['sigma'])
        for target,values in [('overnight',gap),('regular_session',regular),('gap_adjusted_daily',r-gap_mu)]:
            if target=='gap_adjusted_daily':
                actual=float(r[i]-gap_mu);mu=float(s['mu']-gap_mu);scale=s['sigma']
            else:
                model=gapmodel if target=='overnight' else ridge_fit(x[tr],values[tr]/sigma0[tr]);mu=float(apply(model,x[i])*s['sigma'])
                scale=max(.001,float(np.std(values[tr])));actual=float(values[i])
            for method,location in [('zero_location',0.),('regularized_location',mu)]:
                law=Law.build(np.expm1(location+scale*grid));out.append(dict(day=f.index[i],target_type=target,clock='native_0910',model=method,law=len(laws),predictable_gap_mu=gap_mu,
                    n_train=len(tr),**score(law,float(np.expm1(actual)),1)));laws.append(law)
        # After09:20 bar completion, both the gap and first five-minute return
        # can be predictors of the remaining return, never of a native law.
        values=f.remaining_after_0920.to_numpy();first=np.log(f.price_0920/f.open).to_numpy()
        postx=np.c_[x,gap,first];eligible=tr[np.isfinite(values[tr])&np.isfinite(first[tr])]
        if len(eligible)>=60 and np.isfinite(values[i]) and np.isfinite(first[i]):
            model=ridge_fit(postx[eligible],values[eligible]);mu=float(apply(model,postx[i]));scale=max(.001,float(np.std(values[eligible])))
            for method,loc in [('zero_location',0.),('regularized_location',mu)]:
                law=Law.build(np.expm1(loc+scale*grid));out.append(dict(day=f.index[i],target_type='remaining_after_0920',clock='postopen_0920_completed_bar',model=method,law=len(laws),predictable_gap_mu=gap_mu,n_train=len(eligible),**score(law,float(np.expm1(values[i])),1)));laws.append(law)
    write('daily/component-cases.csv.gz',pd.DataFrame(out));store('daily/component-laws.npz',laws)
    with sqlite3.connect(OUT/'database/daily-innovations.sqlite') as con:
        pre.dropna(subset=['day']).reset_index().to_sql('prequential_innovations',con,if_exists='replace',index=False)
        pd.DataFrame(out).to_sql('component_forecasts',con,if_exists='replace',index=False)
    daily=pd.read_csv(OUT/'daily/cases.csv.gz');book=loadbook('daily/laws.npz');inn=[]
    for r0 in daily.itertuples(index=False):
        i=int(r0.origin_index);law=piece(book,int(r0.law));base=float(pre.expected_return.iloc[i]);shifted=Law(law.atoms-base,law.weights)
        target=float(arithmetic[i]);s=float(pre.predictive_sd.iloc[i]);event=abs(target)>2*s
        prob=float(shifted.weights[abs(shifted.atoms)>2*s].sum())
        inn.append(dict(day=r0.day,model=r0.model,actual_innovation=target,predicted_innovation=shifted.moments()[0],innovation_mae=abs(shifted.moments()[0]-target),innovation_crps=shifted.crps(target),
            innovation_sign_p=shifted.positive(),innovation_sign_brier=(shifted.positive()-(target>0))**2,extreme_probability=prob,extreme_event=event,extreme_brier=(prob-event)**2))
    write('daily/innovation-target-cases.csv.gz',pd.DataFrame(inn))
    save('daily/diagnostic-contract.json',dict(created_at_utc=now(),gap_adjustment='Native diagnostic target is realized daily log return minus its PREVIOUSLY predicted gap, not minus actual future gap. Not the original total-return sign target.',
        postopen='Authentic9:19 minute-start candle closes09:20. Use only after completed-bar availability; target close/09:20price. This lane is separate from09:10 and is a historical timestamp reconstruction, not genuine old issuance.',
        magnitude='Models predict magnitudes/squared standardized prequential residuals. This does not establish predictability of sign. QLIKE uses strictly positive numerical floors.',
        states='External state forecasts evaluated on raw next observations transformed with origin-only training medians/scales; no retrospectively smoothed state.'))
    print('Innovation structure, daily component/gap controls, state and coefficient diagnostics saved.',flush=True)

if __name__=='__main__':main()
