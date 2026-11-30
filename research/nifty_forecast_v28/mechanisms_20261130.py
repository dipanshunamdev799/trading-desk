"""Economic transmission, post-release diffusion and dated constituent exposure."""
import numpy as np,pandas as pd
from scipy.special import ndtri
from .study_20261130 import *
from .database_20261130 import GROUPS,INTERACTIONS,BASE,innovation
from .endpoint_20261130 import transform,parent_data
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import score


def ridge(x,y,current,penalty=125.):
    z,q,tf=transform(x,current);A=np.c_[np.ones(len(z)),z]
    b=np.linalg.solve(A.T@A+np.diag([1.]+[penalty]*(A.shape[1]-1)),A.T@y)
    return float(np.r_[1.,q]@b),y-A@b,dict(beta=b,transform=tf)


def transmission():
    if (OUT/'mechanisms/transmission-cases.csv.gz').exists():raise RuntimeError('Preserve completed transmission')
    F=pd.read_csv(OUT/'database/features.csv',index_col=0);m=pd.read_csv(V25/'database/daily-observations.csv',index_col=0)
    designs={'common_controls':BASE,**{k:BASE+v for k,v in GROUPS.items()},**{k:BASE+GROUPS[g]+[v] for k,(g,v) in INTERACTIONS.items()}}
    # Explicit level/change/surprise comparison, exploratory within the predeclared mechanisms.
    designs.update(oil_fx_levels=BASE+['oil_level','inr_level'],rates_levels=BASE+['rate_level','curve_level'],
                   statistical_innovations=BASE+['oil_innov','inr_innov','rate_innov','copper_innov'])
    F['random_oil_fx_product']=F.oil_fx_product*np.random.default_rng(SEED).choice([-1,1],len(F))
    designs['random_interaction']=BASE+GROUPS['oil_fx_add']+['random_oil_fx_product']
    rows=[];states=[]
    for h in (5,21):
        e,_=parent_data(h)
        for c in e.itertuples():
            i=m.index.get_loc(c.day);tr=np.arange(max(42,i-h-251),i-h+1)
            y=np.array([np.sum(m.daily_log.iloc[j:j+h]) for j in tr]);actual=float(np.log1p(c.actual))
            for name,cols in designs.items():
                X=F[cols].to_numpy();pred,resid,fit=ridge(X[tr],y,X[i])
                rows.append(dict(day=c.day,horizon=h,cohort=c.cohort,model=name,predicted_log_return=pred,actual_log_return=actual,squared_error=(pred-actual)**2,n_train=len(tr)))
                states.append(dict(day=c.day,horizon=h,model=name,training_last=str(m.index[int(tr[-1])+h-1]),fit=fit))
    write('mechanisms/transmission-cases.csv.gz',pd.DataFrame(rows));save('mechanisms/transmission-fitted-states.json',states)
    print('Transmission fits complete',len(rows),flush=True)


def events():
    if (OUT/'events/response-cases.csv').exists():raise RuntimeError('Preserve completed events')
    F=pd.read_csv(OUT/'database/features.csv',index_col=0);levels=pd.read_csv(OUT/'database/asof-levels.csv',index_col=0)
    m=pd.read_csv(V25/'database/daily-observations.csv',index_col=0);events=pd.read_csv(OUT/'database/authenticated-events.csv')
    closes=pd.to_datetime(m.index+' 15:30:00+05:30',utc=True).as_unit('ns').astype('int64').to_numpy()
    records=[]
    for ev in events.itertuples():
        announce=pd.Timestamp(ev.announce_ist).tz_convert('UTC').value
        j=int(np.searchsorted(closes,announce+15*60e9));i=j+1
        if i>=len(m):continue
        # Full first reacting cash session must complete; only next morning is used for forecasting.
        reaction=float(m.daily_log.iloc[j]);day=m.index[i]
        fx=float(np.log(levels.usdinr.iloc[i]/levels.usdinr.iloc[j]))
        oil=float(np.log(levels.brent_front.iloc[i]/levels.brent_front.iloc[j]))
        bond=float(levels.fred_dgs10.iloc[i]-levels.fred_dgs10.iloc[j])
        for h in (5,21):
            if i+h>len(m):continue
            future=float(np.sum(m.daily_log.iloc[i:i+h]));rv=float(np.sqrt(252*np.mean(m.daily_log.iloc[i:i+h].to_numpy()**2)))
            records.append(dict(event_id=ev.event_id,family=ev.family,announcement=ev.announce_ist,source_url=ev.source_url,source_file=ev.source_file,source_sha256=ev.source_sha256,
                reaction_day=m.index[j],decision_day=day,i=i,horizon=h,mature_index=i+h-1,reaction_log_return=reaction,fx_response=fx,oil_response=oil,bond_response=bond,
                subsequent_log_return=future,subsequent_RV=rv,rate_change_bp=getattr(ev,'change_bp',np.nan),headline_value=getattr(ev,'headline_value',np.nan),
                label='Observed first full eligible cash-session response and accompanying as-of market changes; not an isolated announcement effect'))
    t=pd.DataFrame(records);write('events/response-cases.csv',t)
    rows=[];state=[]
    for h in (5,21):
        g=t[t.horizon.eq(h)].sort_values(['i','event_id']).reset_index(drop=True)
        for k,c in enumerate(g.itertuples()):
            tr=np.flatnonzero(g.mature_index.to_numpy()<c.i)
            # Several events can share a reaction date. One date is one training episode.
            tr=g.iloc[tr].drop_duplicates('decision_day').index.to_numpy()
            if len(tr)<12:continue
            for arm,cols in [('reaction_only',['reaction_log_return']),('cross_asset_response',['reaction_log_return','fx_response','oil_response','bond_response'])]:
                X=g[cols].to_numpy(float);y=g.subsequent_log_return.to_numpy()
                pred,res,fit=ridge(X[tr],y[tr],X[k]);sd=float(np.std(res)*np.sqrt(len(tr)/max(1,len(tr)-len(cols)-1)))
                atoms=np.expm1(pred+max(sd,.002)*ndtri((np.arange(257)+.5)/257));law=Law.build(atoms)
                sc=score(law,float(np.expm1(c.subsequent_log_return)),h)
                rows.append(dict(event_id=c.event_id,family=c.family,day=c.decision_day,horizon=h,model=arm,n_training_dates=len(tr),**sc))
                state.append(dict(event_id=c.event_id,horizon=h,model=arm,log_mean=pred,log_sd=sd,training_ids=g.event_id.iloc[tr].tolist(),fit=fit))
    write('events/forecast-cases.csv.gz',pd.DataFrame(rows));save('events/fitted-states.json',state)
    # Exact protected parent comparisons are possible only on the intersection, never replace the population.
    comparisons=[]
    for h in (5,21):
        e,_=parent_data(h);p=e.set_index('day')
        for row in pd.DataFrame(rows).query('horizon == @h').itertuples():
            if row.day in p.index:comparisons.append(dict(day=row.day,horizon=h,event_id=row.event_id,model=row.model,brier=row.brier,parent_brier=float(p.at[row.day,'brier']),crps=row.crps,parent_crps=float(p.at[row.day,'crps'])))
    write('events/matched-parent-cases.csv',pd.DataFrame(comparisons))
    save('events/receipt.json',dict(recorded_at_utc=now(),announcements=len(events),distinct_announcements=t.event_id.nunique(),distinct_reaction_dates=t.decision_day.nunique(),counts=t.drop_duplicates('event_id').groupby('family').size().to_dict(),outcome_counts=t.groupby(['family','horizon']).size().reset_index(name='n').to_dict('records'),consensus_available=False,interpretation='Policy changes/first-release values are not consensus surprises. Pooled post-response forecasts are auxiliary event populations. Small, overlapping macro episodes; no event-specific elaborate models. Budget:2, GDP:4 at most, cannot support distinct fitted families.',time_gate='Announcement+15min precedes reaction cash close; reaction complete before next-morning decision; future targets fully mature before subsequent training.'))
    print('Events response rows',len(t),'forecasts',len(rows),flush=True)


def constituents():
    if (OUT/'constituents/date-cases.csv').exists():raise RuntimeError('Preserve completed constituents')
    source=ROOT/'artifacts/nifty_forecast_v21/2026-11-25/run-001/component-panel.npz';z=np.load(source)
    F=pd.read_csv(OUT/'database/features.csv',index_col=0)
    assert np.array_equal(z['days'],F.index.to_numpy())
    X=F[['oil_innov','inr_innov','rate_innov','copper_innov']].to_numpy(float)
    y=z['target5'][:,:,0].astype(float);market=z['index5'];beta=z['beta'];weights=z['weights'];sector=z['sector'];eligible=z['eligible'];days=z['days'];sym=z['symbols']
    e,_=parent_data(5);wanted=set(e.day);rows=[];exposures=[]
    for i,day in enumerate(days):
        if day not in wanted:continue
        tr=np.arange(max(42,i-5-251),i-5+1)
        # Predict active return after conditioning on the shared future index outcome in training.
        # The evaluation target is also this explicitly labeled active component, not a tradable full stock law.
        prediction=np.zeros(len(sym));nobs=np.zeros(len(sym),int)
        for j in range(len(sym)):
            yy=y[:,j]-beta[:,j]*market
            use=tr[np.isfinite(yy[tr])&eligible[tr,j]]
            if len(use)<60 or not eligible[i,j]:continue
            pred,_,fit=ridge(X[use],yy[use],X[i]);prediction[j]=pred;nobs[j]=len(use)
            if num:=int(np.sum(weights[i]>0)):
                if weights[i,j]>0:exposures.append(dict(day=day,symbol=str(sym[j]),sector=int(sector[i,j]),weight=float(weights[i,j]),predicted_active_return=pred,n_train=len(use)))
        ok=eligible[i]&np.isfinite(y[i])&np.isfinite(beta[i])&(weights[i]>0)
        w=np.where(ok,weights[i],0);coverage=float(w.sum())
        if coverage<.90:continue
        w=w/w.sum();active=np.nan_to_num(y[i]-beta[i]*market[i],nan=0.)
        actual=float(w@active);pred=float(w@prediction)
        # Date-preserving random assignment within sectors: common macro state is untouched.
        perms=[]
        for seed in range(39):
            pp=prediction.copy();rng=np.random.default_rng(SEED+seed+i*61)
            for sec in np.unique(sector[i,ok]):
                ids=np.flatnonzero(ok&(sector[i]==sec));pp[ids]=prediction[rng.permutation(ids)]
            perms.append(float(w@pp))
        rows.append(dict(day=day,horizon=5,coverage=coverage,stocks=int(ok.sum()),active_actual=actual,active_prediction=pred,baseline_squared_error=actual**2,squared_error=(actual-pred)**2,
            permutation_mean_squared_error=float(np.mean((actual-np.array(perms))**2)),permutation_predictions=json.dumps(perms),trained_positive_weight_stocks=int(((nobs>=60)&(weights[i]>0)).sum())))
    write('constituents/date-cases.csv',pd.DataFrame(rows));write('constituents/weighted-exposure-cases.csv.gz',pd.DataFrame(exposures))
    save('constituents/receipt.json',dict(recorded_at_utc=now(),source=dict(file=str(source.relative_to(ROOT)),sha256=sha(source)),date_count=len(rows),stock_rows=len(exposures),independent_unit='Forecast date/market episode, not stocks',weights='Authentic V21 guarded dated weight panel; >90% observed weight required',exposure='Statistically fitted macro-state active-return sensitivity, not issuer-disclosed revenue/import/interest-duration exposure.',target='5-session stock return minus past-fitted stock beta times same realized future index return; weighted active component only. Not a full stock/index forecast law.',cross_sectional_null='39 within-sector date-preserving permutations; factor state and market outcome fixed. No new macro episodes created.'))
    print('Constituent exposure dates',len(rows),'weighted stock rows',len(exposures),flush=True)


if __name__=='__main__':
    import sys
    mode=sys.argv[1] if len(sys.argv)>1 else 'all'
    if mode in ['transmission','all']:transmission()
    if mode in ['events','all']:events()
    if mode in ['constituents','all']:constituents()
