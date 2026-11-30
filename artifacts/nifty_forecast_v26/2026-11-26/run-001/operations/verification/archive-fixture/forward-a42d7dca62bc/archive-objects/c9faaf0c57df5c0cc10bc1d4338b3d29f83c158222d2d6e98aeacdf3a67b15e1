"""Exact protected point-risk continuations; event laws are not OHLC laws."""
import copy,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2
from research.nifty_forecast_v13.volatility import volatility_model,garch_fit
from research.nifty_forecast_v14.volatility import filter_garch,forecast_variance,MINV,MAXV,fit_garch,PROC_SPEC
from .forecast_engine.native_core import ROOT,OUT,sha,emit,now,root_for,align_one,Law,PipelineFailure

def replay():
    v13=root_for(13);v14=root_for(14);v22=root_for(22)
    old=pd.read_csv(v22/'india-protected-point-risk-cases.csv.gz');rows=[]
    ledger=json.loads((v13/'volatility-fit-ledger.json').read_text())['fits']
    coeff={(int(r['horizon']),r['origin'][:7]):np.asarray(r['parameters']) for r in ledger if r['model']=='gjr'}
    process=pd.read_csv(v14/'process-risk-predictions.csv').set_index(['horizon','origin','model'])
    proc=pd.read_csv(v14/'daily-process-features.csv',index_col=0);returns=proc.daily_log_return*100
    fits=json.loads((v14/'process-fits.json').read_text())
    for h,name in [(5,'raw_iv'),(5,'fixed_iv_rv'),(21,'GJR'),(21,'student_EGARCH')]:
        x=pd.read_csv(v14/f'features-{h}.csv',index_col=0);x13=pd.read_csv(v13/f'features-{h}.csv',index_col=0)
        y=pd.read_csv(v14/f'targets-{h}.csv',index_col=0)
        for r in old[(old.horizon==h)&(old.model==name)].itertuples():
            if name=='raw_iv':pred=float(np.clip(x.at[r.origin,'atm'],.027,.90))
            elif name=='fixed_iv_rv':pred=float(np.sqrt(.75*np.clip(x.at[r.origin,'atm'],.027,.90)**2+.25*y.at[r.origin,'trailing_at_origin']**2))
            elif name=='GJR':pred=float(volatility_model(x13.loc[:r.origin,'market_return'].dropna().to_numpy()*100,h,'gjr',coeff[h,r.origin[:7]]))
            else:
                fit=next(x for x in fits if x['method']=='egarch_student' and x['origin'][:7]==r.origin[:7] and x['fit_last']<=r.origin)
                par=copy.deepcopy(fit['parameters']);values=returns.loc[fit['fit_first']:r.origin].to_numpy()
                par['next_variance']=float(np.clip(filter_garch(values,np.zeros(len(values)),par,par['initial'])[-1],MINV,MAXV));curve=forecast_variance(par,np.zeros(21));pred=float(np.sqrt(curve[:h].mean()*252)/100)
                assert abs(pred-float(process.loc[h,r.origin,'egarch_student'].prediction))<1e-11
            p=float(chi2.sf(h*(1.25*y.at[r.origin,'trailing_at_origin']/pred)**2,h))
            rows.append(dict(model=name,horizon=h,day=r.day,volatility_error=abs(pred-r.pred_vol),probability_error=abs(p-r.p)))
    f=pd.DataFrame(rows);assert f.volatility_error.max()<1e-11 and f.probability_error.max()<1e-10
    emit(OUT/'risk/replay.json',dict(state='VERIFIED',checked_at_utc=now(),cases=len(f),maximum_volatility_error=float(f.volatility_error.max()),maximum_probability_error=float(f.probability_error.max()),identities='Weeklyraw_iv,fixed_iv_rv;monthlyV13GJR,V14studentEGARCH;all08:55informationcarriedto09:10. Bernoulli expansion laws distinct from point RV and OHLC distributions.'))
    (OUT/'risk').mkdir(exist_ok=True);f.to_csv(OUT/'risk/replay-cases.csv',index=False);return f

def generate(ctx,data):
    home=OUT/f'risk/{ctx.day}';home.mkdir(parents=True,exist_ok=True);rows=[];laws=[]
    r=np.log(data['cash'].close).diff();v13=root_for(13);v14=root_for(14)
    ledger=json.loads((v13/'volatility-fit-ledger.json').read_text())['fits']
    oldx=pd.read_csv(v13/'features-21.csv',index_col=0)
    newer=r[r.index>oldx.index[-1]];tape=pd.concat([oldx.market_return.dropna(),newer]).dropna()
    fits=[x for x in ledger if x['model']=='gjr' and int(x['horizon'])==21 and x['origin'][:7]==ctx.completed_session[:7] and x['last']<=ctx.completed_session]
    if fits:original=fits[0];z=np.asarray(original['parameters'])
    else:
        # The archived monthly evaluation ends in October. A production
        # November forecast must estimate the unchanged V13 process at its
        # own first completed November reference, not reuse October params.
        first=next(d for d in tape.index if d[:7]==ctx.completed_session[:7]);training=tape.loc[:first]
        z,ok=garch_fit(training.to_numpy()*100,'gjr')
        if not ok:raise PipelineFailure('BLOCKED BY REPLAY','NewprotectedGJRmonthlyoptimizerdidnotconverge')
        original=dict(origin=first,last=first,start=training.index[0],horizon=21,model='gjr',parameters=z.tolist(),optimizer_success=ok,classification='ExplicitproductionmonthlycontinuationoftheunchangedV13schedule;notanewhistoricalevaluationcase')
        emit(home/'GJR-new-month-fit.json',original)
    gjr=float(volatility_model(tape.loc[:ctx.completed_session].to_numpy()*100,21,'gjr',z))
    proc=pd.read_csv(v14/'daily-process-features.csv',index_col=0);close=pd.concat([proc.path_close.loc[:'2026-11-17'],data['cash'].close.loc[data['cash'].index>'2026-11-17']]);ret=np.log(close).diff().fillna(0)*100
    fits=[f for f in json.loads((v14/'process-fits.json').read_text()) if f['method']=='egarch_student' and f['origin'][:7]==ctx.completed_session[:7] and f['fit_last']<=ctx.completed_session]
    if fits:fit=fits[0]
    else:
        first=next(d for d in ret.index if d[:7]==ctx.completed_session[:7]);i=ret.index.get_loc(first);lo=max(1,i-300+1);values=ret.iloc[lo:i+1].to_numpy()
        par=fit_garch(values,np.zeros(len(values)),PROC_SPEC['egarch_student'])
        if not par.get('ok'):raise PipelineFailure('BLOCKED BY REPLAY','NewprotectedStudentEGARCHmonthlyoptimizerdidnotconverge')
        fit=dict(origin=first,fit_first=ret.index[lo],fit_last=first,method='egarch_student',parameters=par,classification='ExplicitunchangedV14first-completed-monthproductionfitboundary')
        emit(home/'EGARCH-new-month-fit.json',fit)
    par=copy.deepcopy(fit['parameters']);values=ret.loc[fit['fit_first']:ctx.completed_session].to_numpy()
    par['next_variance']=float(np.clip(filter_garch(values,np.zeros(len(values)),par,par['initial'])[-1],MINV,MAXV));curve=forecast_variance(par,np.zeros(21));egarch=float(np.sqrt(curve.mean()*252)/100)
    for h,name in [(5,'raw_iv'),(5,'fixed_iv_rv'),(21,'GJR'),(21,'student_EGARCH')]:
        trailing=float(np.sqrt(252*np.mean(r.loc[:ctx.completed_session].tail(h).to_numpy()**2)))
        iv=float(np.clip(align_one(ctx.completed_session,h,data['official'],data['surface'],ctx)['atm'],.027,.90))
        value=iv if name=='raw_iv' else np.sqrt(.75*iv*iv+.25*trailing*trailing) if name=='fixed_iv_rv' else gjr if name=='GJR' else egarch
        p=float(chi2.sf(h*(1.25*trailing/value)**2,h));law=Law.build(np.array([0.,1.]),np.array([1-p,p]));laws.append(law)
        rows.append(dict(model=name,horizon=h,kind='point_annualized_volatility_and_Bernoulli_25percent_expansion',source_clock='08:55',point_volatility=float(value),trailing_horizon_rms=trailing,expansion_probability=p,law=len(laws)-1,reference_session=ctx.completed_session,parameter_fit_last=ctx.completed_session if name in ['raw_iv','fixed_iv_rv'] else original['last'] if name=='GJR' else fit['fit_last']))
    from .forecast_engine.native_core import exact_law_store
    exact_law_store(home/'event-laws.npz',laws);emit(home/'receipt.json',dict(state='VERIFIED',generated_at_utc=now(),decision=ctx.__dict__,models=rows,proof='operations/risk/replay.json',GJR_parameters=z.tolist(),EGARCH_parameters=par,classification='Forecast-only reconstructed risk references; actual native issuance gate remains required. RV point values are not full OHLC or continuous RV laws.'))
    return rows
