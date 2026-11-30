"""Prospective experimental zero daily log-drift GJR control; forecast only."""
import copy,joblib
from .native_core import *
from .database import load
from .generate import simulate,common_random

IDENTIFIER='V25zero_daily_GJR_fixed_November_fit'

def generate(ctx,data,n=4096):
    if ctx.day[:7]!='2026-11':raise PipelineFailure('BLOCKED BY REPLAY','This registered control explicitly holds the November2026 fit; later months require a new separately recorded monthly fit')
    archive=OUT/'models/preparation.joblib';prepared=joblib.load(archive);frame=load().copy()
    # The original research database remains immutable. Extend a private frame
    # with completed verified OHLC, preserving the original466-row prefix.
    oldlen=len(frame)
    for day in ctx.new_sessions:
        row=data['cash'].loc[day];previous=float(frame.close.iloc[-1]);f={c:np.nan for c in frame.columns}
        f.update(open=float(row.open),high=float(row.high),low=float(row.low),close=float(row.close),previous_close=previous,
                 overnight_log=float(np.log(row.open/previous)),regular_log=float(np.log(row.close/row.open)),daily_log=float(np.log(row.close/previous)))
        f['trailing_sigma']=float(frame.daily_log.tail(21).std());frame.loc[day]=f
    assert frame.index[-1]==ctx.completed_session
    np.testing.assert_allclose(frame.close.loc[data['cash'].index],data['cash'].close,atol=.05,rtol=0)
    fit=prepared['monthly']['2026-11'];start=int(fit['training'][0]);par=copy.deepcopy(fit['processes']['gjr'])
    returns=frame.daily_log.to_numpy(float);filtered=filter_garch(100*returns[start:],np.zeros(len(frame)-start),par,par['initial'])
    par['next_variance']=float(filtered[-1]/10000)
    base=copy.deepcopy(prepared['states'][max(prepared['states'])]);i=len(frame)
    tr=np.flatnonzero(np.isfinite(returns)&np.isfinite(frame.trailing_sigma.to_numpy(float)))[-252:]
    base.update(day=ctx.day,training=tr,mu=0.,sigma=max(.002,float(frame.daily_log.tail(21).std())),process=dict(gjr=par),latest_mature_ns=pd.Timestamp(ctx.completed_session+'T18:00:00+05:30').tz_convert('UTC').value)
    # All conditional location/state models are excluded by zero_gjr_student.
    # The retained unused slots merely satisfy the unmodified root API.
    path,recipe=simulate(base,frame,i,'zero_gjr_student',n,random=common_random(i,n,925))
    assert np.isfinite(path).all() and (path[:,:,1]>=np.maximum(path[:,:,0],path[:,:,3])).all() and (path[:,:,2]<=np.minimum(path[:,:,0],path[:,:,3])).all()
    home=OUT/f'pipeline/v25-control/{ctx.day}';home.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(home/'joint-ohlc-log-support.npz',path=path,horizons=np.array([1,3,5,10,15,21]),target_sessions=np.array(ctx.targets),seed=recipe['seed'])
    laws={h:Law.build(np.expm1(path[:,h-1,3].astype(float))) for h in [1,3,5,10,15,21]}
    exact_law_store(home/'endpoint-laws.npz',list(laws.values()))
    receipt=dict(state='VERIFIED',generated_at_utc=now(),identifier=IDENTIFIER,decision=ctx.__dict__,classification='Experimental prospective control, late reconstruction; no predictive superiority or genuine issue claimed',
        generator_source=fingerprint(SRC/'generate.py'),qualification='Experimental control only; weak comparative scores, no approved V25 candidate or predictive superiority',path_support_file='joint-ohlc-log-support.npz',
        source=fingerprint(archive),fit_month='2026-11',fit_last=fit['fit_last'],fit_first=frame.index[start],filter_last=ctx.completed_session,parameters=par,
        conditional_log_drift=0.,innovation='Student6, unit-variance standardized',training_ohlc_first=frame.index[tr[0]],training_ohlc_last=frame.index[tr[-1]],training_candles=len(tr),
        original_database_rows=oldlen,new_completed_rows=len(frame)-oldlen,recipe=recipe,coherence='One21-session daily OHLC support; all endpoints are prefixes of the same law. Gap/excursion prototypes are completed training candles only.',
        endpoints=[dict(horizon=h,law=j,p=law.positive(),mean=law.moments()[0],variance=law.moments()[1]) for j,(h,law) in enumerate(laws.items())],new_issues=0,orders=0)
    emit(home/'receipt.json',receipt);return laws,receipt

def fingerprint(path):return dict(file=str(path.relative_to(ROOT)),sha256=sha(path))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--decision-date',required=True);p.add_argument('--draws',type=int,default=4096);a=p.parse_args()
    ctx=Decision.make(a.decision_date);data=prepare(ctx);laws,receipt=generate(ctx,data,a.draws)
    print(IDENTIFIER,'generated',a.draws,'coherent daily paths; no issue',flush=True)
