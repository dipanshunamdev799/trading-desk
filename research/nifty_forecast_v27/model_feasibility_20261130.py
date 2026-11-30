"""Read-only source/state recovery for excluded model families; no issue path."""
import datetime,io,json,os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['PYTHONDONTWRITEBYTECODE']='1'
import joblib,numpy as np,pandas as pd
from urllib.parse import quote
from .operational_review_20261130 import ROOT,REVIEW,sha,emit,get,now

HOME=REVIEW/'model-feasibility'
V25=ROOT/'artifacts/nifty_forecast_v25/2026-11-26/run-001'

def var_state_audit():
    from research.nifty_forecast_v25.models import fit_state_transition
    from research.nifty_forecast_v25.database import FIELDS
    prep=joblib.load(V25/'models/preparation.joblib');f=pd.read_csv(V25/'database/daily-observations.csv',index_col=0)
    p=pd.read_csv(V25/'database/prequential-innovations.csv').set_index('origin_index').reindex(np.arange(len(f)))
    x=f[FIELDS].to_numpy(float);r=f.daily_log.to_numpy(float);sigma=np.maximum(f.trailing_sigma.to_numpy(float),.002);baseline=p.mu_log.to_numpy(float);checks=[]
    for i in sorted(prep['states'])[-3:]:
        s=prep['states'][i];tr=np.asarray(s['training'],int);refit=fit_state_transition(x,r,sigma,baseline,tr[tr<i-1]);old=s['transition'];errors={}
        for key in ['center','scale','A','residuals','training']:
            a=np.asarray(refit[key]);b=np.asarray(old[key]);assert a.shape==b.shape
            errors[key]=float(np.max(abs(a-b))) if a.size else 0.
            np.testing.assert_allclose(a,b,atol=2e-13,rtol=0)
        checks.append(dict(day=str(f.index[i]),origin_index=int(i),eligible_pairs=len(refit['training']),residual_shape=list(refit['residuals'].shape),max_abs_error=errors,spectral_radius=refit['spectral_radius']))
    sources=[V25/'models/preparation.joblib',V25/'database/daily-observations.csv',V25/'database/prequential-innovations.csv',ROOT/'research/nifty_forecast_v25/models.py',ROOT/'research/nifty_forecast_v25/generate.py',ROOT/'research/nifty_forecast_v25/native_v25.py']
    result=dict(state='HISTORICAL TRANSITION REPLAY VERIFIED; CURRENT PRODUCTION BLOCKED BY REPLAY',checked_at_utc=now(),checks=checks,fields=FIELDS,units='Daily returns and ridge baseline are log returns; trailing sampleSD is in daily log units; transition residual is standardized log-return error plus4 jointly paired standardized state errors. Percent returns belong only to GARCH filtering and variance must divide10000.',database_rows=len(f),last_observed=str(f.index[-1]),last_fitted_state=prep['states'][max(prep['states'])]['day'],transition_recipe='Training-only median/SD/clips; Ridge25 toward0.8I; radius cap0.98; both next-state and return mature before cutoff; prequential mu_log, never arithmetic innovation substituted.',production_gap='native_v25.py implements zero-drift fixed-November GJR control only, not fitted VAR. Need exact dated six-feature extension (4external+lagdaily+log21sampleSD), sequential past-only daily ridge baseline for every new date, joint return/next-state residual pool, current fit/filter/month boundary and source-bound fullOHLC replay before this candidate can be issued.',source_bindings=[dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in sources],promotion=False,new_issues=0,orders=0)
    emit(HOME/'var-state-replay.json',result);return result

def select_bar(candles,day,cut,max_age,reference=False):
    # Same pure timing recipe as the preserved original forward_issue.py.
    values=[]
    for c in candles:
        st=pd.Timestamp(c[0]).tz_convert('Asia/Kolkata');end=st+pd.Timedelta(minutes=5);available=end+pd.Timedelta(minutes=5)
        if st.date().isoformat()==day and (end if reference else available)<=cut and (cut-end).total_seconds()<=60*max_age and c[4]>0:values.append((end,available,float(c[4])))
    return max(values) if values else None

def recover_gift_residuals():
    from research.nifty_forecast_v24.forward import credential
    from research.nifty_forecast_v17 import gift
    token=credential()
    if not token:raise RuntimeError('Read-only source credential unavailable')
    home=HOME/'gift-late-source-recovery';home.mkdir(parents=True,exist_ok=True)
    raw,receipt=get('https://api.upstox.com/v3/historical-candle/'+quote('GLOBAL_INDEX|SGX NIFTY',safe='')+'/minutes/5/2026-11-27/2026-11-17',home/'gift-5m-17-27.json',token)
    if raw is None:return dict(state='BLOCKED BY DATA',reason='Dated historical GIFT source request failed',receipt=receipt)
    candles=json.loads(raw)['data']['candles']
    raw,_=get('https://api.upstox.com/v3/historical-candle/'+quote('NSE_INDEX|Nifty 50',safe='')+'/days/1/2026-11-27/2026-11-17',home/'cash-daily-17-27.json',token)
    if raw is None:return dict(state='BLOCKED BY DATA',reason='Dated cash source request failed')
    bars={pd.Timestamp(c[0]).tz_convert('Asia/Kolkata').date().isoformat():np.array(c[1:5],float) for c in json.loads(raw)['data']['candles']}
    days=['2026-11-17','2026-11-18','2026-11-19','2026-11-20','2026-11-23','2026-11-25','2026-11-26','2026-11-27'];official={};sources=[]
    proof_path=next((REVIEW/'fresh-sources').glob('*/dual-source-verification.json'));known=json.loads(proof_path.read_text())['official_ohlc']
    for d in days:
        if d in known:value=np.asarray(known[d],float)
        else:
            raw,rec=get(f'https://nsearchives.nseindia.com/content/indices/ind_close_all_{pd.Timestamp(d):%d%m%Y}.csv',home/(d+'.csv'));sources.append(rec)
            if raw is None:raise RuntimeError('Missing official cash date '+d)
            f=pd.read_csv(io.BytesIO(raw),skipinitialspace=True);key=f['Index Name'].str.lower().str.replace(r'[^a-z0-9]','',regex=True);f=f[key.eq('nifty50')]
            assert len(f)==1 and pd.to_datetime(f['Index Date'],dayfirst=True).dt.strftime('%Y-%m-%d').iloc[0]==d
            value=f[['Open Index Value','High Index Value','Low Index Value','Closing Index Value']].iloc[0].to_numpy(float)
        assert d in bars and np.max(abs(value-bars[d]))<=.05
        official[d]=value
    frozen=ROOT/'artifacts/nifty_forecast_v17/2026-11-25/run-001/gift-decision-clock.csv';table=pd.read_csv(frozen);t=table[table.clock.eq('08:55')&table.return_1530.notna()&table.day.le('2026-11-17')].sort_values('day').tail(160)
    history=[dict(day=r.day,residual=float(r.gap-r.return_1530)) for r in t.itertuples()];rows=[];missing=[]
    for previous,d in zip(days[:-1],days[1:]):
        prior=select_bar(candles,previous,pd.Timestamp(previous+'T15:30:00+05:30'),25,True);morning=select_bar(candles,d,pd.Timestamp(d+'T08:55:00+05:30'),20)
        if prior is None or morning is None:missing.append(dict(day=d,prior_anchor=bool(prior),morning_anchor=bool(morning)));continue
        proxy=float(np.log(morning[2]/prior[2]));gap=float(np.log(official[d][0]/official[previous][3]));errors=np.array([q['residual'] for q in history[-160:]])
        atoms=np.expm1(proxy+np.quantile(errors,gift.Q));rows.append(dict(day=d,reference=previous,gift_proxy=proxy,observed_cash_gap_log=gap,gap_minus_gift_log=gap-proxy,rolling160_expected_gap_log=float(np.log1p(atoms).mean()),rolling160_p_positive=float(np.mean(atoms>0)),training_n=len(errors),training_last=history[-1]['day'],prior_bar_end=prior[0].isoformat(),prior_close=prior[2],morning_bar_end=morning[0].isoformat(),morning_model_available=morning[1].isoformat(),morning_close=morning[2],classification='Late historical reconstruction; not proof of actual old receipt, not a forecast issue'))
        history.append(dict(day=d,residual=gap-proxy))
    if missing:state='PARTIAL LATE RECOVERY; MISSING DATED ANCHORS'
    else:state='LATE RESIDUAL LIBRARY RECOVERED; PRODUCTION STILL EXCLUDED'
    nov26=next((r for r in rows if r['day']=='2026-11-26'),None)
    if nov26:assert abs(nov26['gift_proxy']-.003215096382622975)<1e-13
    pd.DataFrame(rows).to_csv(home/'newly-matured-residuals.csv',index=False)
    result=dict(state=state,checked_at_utc=now(),source_candles=len(candles),rows=rows,missing_anchors=missing,original160_residual_source=dict(file=frozen.relative_to(ROOT).as_posix(),sha256=sha(frozen)),dual_source_cash_reference=dict(file=proof_path.relative_to(ROOT).as_posix(),sha256=sha(proof_path)),fresh_official_receipts=sources,production_gap='Source-known late continuation recovers only original bar selection and matured rolling residuals. New-day live morning capture and exact model/history source binding must pass actual08:55 cutoff. Historical acquisition today cannot make a genuine Nov30 issue. Full V23 additionally requires all17 state fields/newly matured origin rows and exact six-market DAX-total-return dispersion.',promotion=False,new_issues=0,orders=0)
    emit(home/'receipt.json',result);return result

def main():
    HOME.mkdir(parents=True,exist_ok=True);v=var_state_audit()
    try:g=recover_gift_residuals()
    except Exception as exc:g=dict(state='BLOCKED BY DATA',reason=type(exc).__name__+': '+str(exc))
    emit(HOME/'summary.json',dict(checked_at_utc=now(),var=v['state'],gift=g,orders=0,new_issues=0));print('VAR historical transition replay3/3; GIFT:',g['state'],flush=True)

if __name__=='__main__':main()
