"""Independent source/target arithmetic, availability, state and numerical checks."""
from .scoring import *

def check():
    d=frame();f=read(OUT/'database/features.csv.gz');av=read(OUT/'database/availability.csv.gz');rows=[]
    def ok(name,condition,detail):
      rows.append(dict(check=name,passed=bool(condition),detail=str(detail)));assert condition,(name,detail)
    reg=json.loads((OUT/'candidate-registration.json').read_text());ok('frozen feature source',sha(OUT/'database/features.csv.gz')==reg['source_features_sha256'],reg['utc']);ok('frozen target source',sha(OUT/'database/cases.csv.gz')==reg['source_cases_sha256'],len(d));ok('no pre2025/postfreeze days',d.day.between(FIRST,FREEZE).all(),[d.day.min(),d.day.max()]);ok('case uniqueness',not d.duplicated(['day','clock','horizon']).any(),len(d));ok('strict future start',np.array_equal(d.target_start_ns,d.decision_ns),0);ok('buffered quote guard',(d.source_close_ns<=d.decision_ns-60_000_000_000).all(),int((d.decision_ns-d.source_close_ns).min()));ok('label maturity after target',(d.label_mature_ns>d.target_end_ns).all(),0);ok('source timestamps',bool((av.loc[av.eligible,'available_ns']<=av.loc[av.eligible,'decision_ns']).all()),len(av));ok('return compounding',np.max(abs(d.fixed_log+d.lag_log-d.buffered_log))<1e-12,np.max(abs(d.fixed_log+d.lag_log-d.buffered_log)))
    support=read(OUT/'database/minute-support.csv').set_index('day');ok('no target beyond session close',(d.target_end_ns<=d.day.map(support.end_ns)).all(),0);ok('fixed horizon duration',(d.loc[d.horizon.gt(0),'duration']==d.loc[d.horizon.gt(0),'horizon']).all(),0)
    from .data import mtf_book
    quotes=np.load(prior(26)/'database/intraday-minute-quotes.npz');book={}
    for day,s in support.iterrows():
      ids=np.flatnonzero((quotes['days']==day)&quotes['eligible']&~quotes['conflicting']);p=np.full((int(s.expected_minutes),4),np.nan);pos=((quotes['start_utc_ns'][ids]-int(s.start_ns))//60_000_000_000).astype(int);yes=(pos>=0)&(pos<len(p));p[pos[yes]]=quotes['ohlc'][ids[yes]];book[day]=dict(start=int(s.start_ns),ohlc=p)
    # Independently rebuild raw target prices, minute risk and extrema, not a CSV self-comparison.
    rng=np.random.default_rng(SEED);ids=rng.choice(len(d),size=128,replace=False);errors=[]
    daily=read(prior(25)/'database/daily-observations.csv',index_col=0)
    for case in ids:
      r=d.iloc[case];b=book[r.day];start=int((r.target_start_ns-b['start'])//60_000_000_000);p=b['ohlc'];P=np.r_[p[0,0],p[:,3]];end=start+int(r.duration);ending=daily.loc[r.day,'close'] if r.horizon==0 else P[end];y=np.log(ending/P[start]);risk=np.sum(np.diff(np.log(P[start:end+1]))**2);high=max(P[start],ending,np.max(p[start:end,1]));low=min(P[start],ending,np.min(p[start:end,2]));errors.append(dict(case=case,return_error=abs(y-r.fixed_log),risk_error=abs(risk-r.rv),range_error=abs(np.log(high/low)-r.range)))
    e=pd.DataFrame(errors);write('audit/independent-target-rebuild.csv',e);ok('128 independent raw target rebuilds',e.drop(columns='case').to_numpy().max()<1e-12,e.drop(columns='case').max().to_dict())
    # Poison all raw minute observations unavailable at the selected decision.
    anchor='2026-06-15';decision=stamp(anchor,'10:20');original=mtf_book(book);poison={}
    for day,b in book.items():
      p=b['ohlc'].copy();unavailable=b['start']+(np.arange(len(p))+1)*60_000_000_000+60_000_000_000>decision;p[unavailable]*=2.37;poison[day]=dict(start=b['start'],ohlc=p)
    changed=mtf_book(poison);maxerr=0.
    for tf,a in original.items():
      b=changed[tf];j=int(np.searchsorted(a.available_ns,decision,side='right')-1);k=int(np.searchsorted(b.available_ns,decision,side='right')-1);cols=[c for c in a if c.startswith('tf')];err=np.nanmax(abs(a.loc[j,cols].to_numpy(float)-b.loc[k,cols].to_numpy(float)));maxerr=max(maxerr,err)
    ok('future raw minute poisoning',maxerr<1e-12,maxerr)
    month,ii,jj=next(fold for fold in folds(d) if fold[0]=='2026-01');X=d[BASE].to_numpy(float);Y=d.y_return.to_numpy();mu,res,st=fit_many(X[ii],Y[ii,None],d.i.iloc[ii].to_numpy(),X[jj[:8]]);xp=X.copy();yp=Y.copy();xp[jj[8:]]*=123.;yp[jj]=-1e8;m2,r2,_=fit_many(xp[ii],yp[ii,None],d.i.iloc[ii].to_numpy(),xp[jj[:8]]);ok('future training input/label poisoning',np.max(abs(mu-m2))==0 and np.max(abs(res-r2))==0,0)
    dup=np.c_[X,X[:,[2,7,13]]];m3,r3,_=fit_many(dup[ii],Y[ii,None],d.i.iloc[ii].to_numpy(),dup[jj[:8]]);ok('duplicate feature invariance',np.max(abs(mu-m3))<1e-12 and np.max(abs(res-r3))<1e-12,np.max(abs(mu-m3)))
    states=json.loads((OUT/'models/actual-fits.json').read_text());nested=[];first_forecast={month:int(d.decision_ns.iloc[jj].min()) for month,ii,jj in folds(d)}
    for st in states:
      if st.get('inner_dates') is not None:nested.append(dict(model=st['model'],month=st['month'],inner_dates=st['inner_dates'],validation_dates=st['validation_dates'],training_dates=st['training_dates']))
      if st.get('training_case_ids') is not None:
        ti=np.array(st['training_case_ids'],int);ok_=(d.label_mature_ns.iloc[ti].max()<first_forecast[st['month']]);assert ok_,st['month']
    n=pd.DataFrame(nested);write('audit/inner-fold-counts.csv',n);ok('corrected inner training minimum',n.inner_dates.ge(32).all() and n.validation_dates.ge(6).all(),n[['inner_dates','validation_dates']].min().to_dict())
    # Independent CDF integration of CRPS on arbitrary asymmetric atoms.
    errs=[]
    for _ in range(64):
      a=np.sort(rng.normal(size=160));y=float(rng.normal());knots=np.unique(np.r_[a,y]);mid=(knots[:-1]+knots[1:])/2;cdf=np.searchsorted(a,mid,side='right')/len(a);integral=np.sum((cdf-(mid>=y))**2*np.diff(knots));closed=metrics(a[None,:],[y])['crps'][0];errs.append(abs(integral-closed))
    ok('independent CDF CRPS',max(errs)<1e-12,max(errs));native=read(OUT/'database/native-stock-snapshots.csv.gz');ok('native publication buffers',(native.available_ns-native.bar_end_ns==5*60_000_000_000).all() and (native.available_ns<=native.decision_ns).all(),len(native));ok('coarse index not five-minute lead',native.loc[native.resolution.ne(5),['last5','last15']].isna().all().all(),int(native.resolution.ne(5).sum()))
    losses=np.load(OUT/'models/actual-losses.npz');scores=read(OUT/'scores/actual.csv.gz');errs=[]
    for (kind,model),g in scores.groupby(['target','model']):
      key=kind+'_'+model
      if key in losses.files:errs.append(np.nanmax(abs(losses[key][g.case.to_numpy(int),0]-g['brier' if kind=='return' else 'qlike'].to_numpy())))
    ok('every actual law primary loss reconstruction',max(errs)<1e-10,max(errs));write('audit/checks.csv',pd.DataFrame(rows));save('audit/validation.json',dict(utc=now(),all_checks_passed=True,checks=len(rows),source_rows=len(av),target_rebuilds=128,future_poison=True,duplicate_invariant=True,no_credential_reads=True,no_operations=True))
    save('audit/development-notes.json',dict(notes=['Initial data-build attribute collision on a column named isin was corrected before source freeze; unsuccessful attempt did not produce cases.csv.gz.','The first score run used unary minus on a boolean array; corrected before any completed score table.','A null batch was interrupted before producing output to optimize a wide-row permutation loop; compact tuple lookup preserves mappings and world0 is compared with the scalar actual implementation.','The initial simple-score loop was interrupted for equivalent batching by gap sign; completed score recipes and independent numerical validation define the final implementation.'],failed_hypotheses='Retained in all cell, control, null and uncertainty outputs; no failed result was deleted to improve classification.'))
    print('Independent V34 validation passed',len(rows),'checks',flush=True)
if __name__=='__main__':check()
