"""08:55/current full cash session and intraday/next full cash session, never pooled labels."""
from .engine import *
from .data import book

def run():
    d=load();b=book();daily=read(prior(25)/'database/daily-observations.csv',index_col=0);pre=read(V33/'database/panel.csv.gz');pre=pre[pre.clock.eq('0855')].sort_values('i');days=list(daily.index);labels={}
    for day,a in b.items():
      if not np.isfinite(a['ohlc']).all():continue
      P=a['P'];v=np.diff(np.log(P));o=daily.loc[day,'open'];close=daily.loc[day,'close'];hi=max(a['ohlc'][:,1].max(),close,o);lo=min(a['ohlc'][:,2].min(),close,o);labels[day]=dict(logvar=np.log(max(v@v,1e-16)),logrange=np.log(max(np.log(hi/lo),1e-12)),logabs=np.log(max(abs(close/o-1),1e-8)),rv1=v@v,range=hi/lo-1,abs_rth=abs(close/o-1),total_abs=abs(close/daily.loc[day,'previous_close']-1),start_ns=a['start'],end_ns=a['end'],special=a['special'],session_minutes=len(a['ohlc']))
    cs=['price_r1','price_r5','price_r21','price_logsig','hf_logrv','hf_logrv5','hf_logrv21','iv_prev','gift_latest','gift_cash_basis','gift_past_bias'];rows=[]
    for i,day in enumerate(days):
      if day in labels:
        f=pre[pre.day.eq(day)].iloc[0];r=dict(issue_day=day,day=day,i=i,clock='0855',plane='premarket_current_cash_session',decision_ns=stamp(day,'08:55'),label_mature_ns=stamp(day,'18:00'),**labels[day]);r.update({c:f.get(c,np.nan) for c in cs});rows.append(r)
    snapshots=d[d.clock.isin(CLOCKS)].drop_duplicates(['day','clock'])
    for r in snapshots[['day','i','clock','decision_ns']+cs].itertuples(index=False):
      i=days.index(r.day)
      if i+1>=len(days) or days[i+1] not in labels:continue
      future=days[i+1];a=dict(issue_day=r.day,day=future,i=int(r.i),clock=r.clock,plane='intraday_next_full_cash_session',decision_ns=int(r.decision_ns),label_mature_ns=stamp(future,'18:00'),**labels[future]);a.update({c:getattr(r,c) for c in cs});rows.append(a)
    x=pd.DataFrame(rows).sort_values(['plane','issue_day','clock']).reset_index(drop=True);write('database/full-session-cases.csv.gz',x);out=[];states=[];laws=[];lawindex=[]
    for plane,a in x.groupby('plane'):
      a=a.reset_index(drop=True);dates=a.i.to_numpy();unique=sorted(a.issue_day.unique())
      for month in sorted(set(day[:7] for day in unique)):
        valid=[day for day in unique if day[:7]==month and (a.issue_day<day).sum()>=40]
        if not valid:continue
        start=valid[0];test=np.flatnonzero(a.issue_day.str[:7].eq(month)&a.issue_day.ge(start));issue=a.decision_ns.iloc[test].min();train=np.flatnonzero(a.issue_day.lt(start)&a.label_mature_ns.lt(issue));past=sorted(a.issue_day.iloc[train].unique())[-252:];train=train[a.issue_day.iloc[train].isin(past).to_numpy()]
        if len(np.unique(dates[train]))<40:continue
        assert a.label_mature_ns.iloc[train].max()<issue
        for name,columns in [('HAR',['hf_logrv','hf_logrv5','hf_logrv21']),('HAR_IV_GIFT',cs)]:
          X=a[columns].to_numpy(float);Y=a[['logvar','logrange','logabs']].to_numpy();mu,res,st=fit_many(X[train],Y[train],dates[train],X[test]);qq=np.quantile(res,(np.arange(160)+.5)/160,axis=0)
          for j,k in enumerate(['logvar','logrange','logabs']):
            atoms=np.exp(mu[:,j,None]+qq[None,:,j]);actual=np.exp(Y[test,j]);sc=score(atoms,actual);ff=pd.DataFrame(sc);ff['plane']=plane;ff['target']=k;ff['model']=name;ff['issue_day']=a.issue_day.iloc[test].to_numpy();ff['day']=a.day.iloc[test].to_numpy();ff['clock']=a.clock.iloc[test].to_numpy();ff['qlike']=metrics(atoms,actual,True)['qlike'] if k=='logvar' else np.nan;out.append(ff);laws.append(atoms);lawindex.append(dict(plane=plane,month=month,target=k,model=name,case_rows=test,atom_start=sum(len(v) for v in laws[:-1]),atom_rows=len(atoms)))
          states.append(dict(plane=plane,month=month,model=name,columns=columns,training_row_ids=train,test_row_ids=test,latest_training_label_ns=int(a.label_mature_ns.iloc[train].max()),earliest_forecast_ns=int(issue),**st))
    write('scores/full-session.csv.gz',pd.concat(out,ignore_index=True));save('models/full-session-fits.json',states);save('laws/full-session-index.json',lawindex);np.savez_compressed(target('laws/full-session-atoms.npz'),atoms=np.concatenate(laws));save('database/full-session-receipt.json',dict(utc=now(),authentic_sessions=466,complete_cash_sessions=len(labels),cases=len(x),premarket='08:55asof priorcash/IV/GIFT only. No currentO input. QV1currentcashsessionexcludesovernight andofficialclosingreconciliation.',next_full='Currentintradayissue to NEXTfullcashsessionO-C/range/QV. StartingnextO islabelonly; labels mature NEXTdate18:00, outerpurgeexcludesunmaturednext-session outcomes. No2026Nov18target or2027.',planes_never_pooled=True,primary_status='Secondary, no primary ranks or replacements',logrange_score='Scores of positive LOGRANGE; arithmetic range stored separately, not interchangeable'))
    print('Premarket and genuinely next full-session planes complete',len(x),flush=True)
if __name__=='__main__':run()
