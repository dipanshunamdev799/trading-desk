"""Verified domestic-only V22 weekly residual continuation and V23 location."""
from .common import *
from .native_weekly import HOME,save_local
from .native_weekly_current import get
from .native_weekly_proxy import current_proxy,anchor_asymmetry
from .native_core import exact_law_store
from research.nifty_forecast_v22.india import DOMESTIC,domestic_inputs,ridge_prediction,target_block
from research.nifty_forecast_v23.laws import Law,logshape
from research.nifty_forecast_v17.daily_equity import stats

def load_law(path,index):
    z=np.load(path,allow_pickle=False);lo,hi=z['offsets'][index:index+2]
    return Law.build(z['atoms'][lo:hi],z['weights'][lo:hi])

def inputs(ctx,data,macro):
    original=domestic_inputs(5);frame=pd.read_csv(root_for(20)/'asof-features.csv.gz');frame=frame[frame.cutoff.eq('preauction_0855')].set_index('day')
    days=frame.index.append(pd.Index([d for d in data['official'].index if d>FREEZE])).append(pd.Index([ctx.day]));assert days.is_unique
    corp=pd.read_csv(HOME/'current-corporate-matrix.csv.gz').set_index('day')
    contribution=pd.read_json(HOME/'preparations'/ctx.day/'proxy-fitted-states.json').set_index('day');contribution.index=contribution.index.astype(str)
    d=original.reindex(days)
    for k in ['reaction_mean']:d[k]=corp[k].reindex(days)
    for k in ['domestic_rotation_finance','eq500_spread5','FII_index_futures_d21','index_futures_detail_hhi_z','iv_prev']:d[k]=macro[k].reindex(days)
    close=data['official'].nifty50
    # V14 retained V12's sample-standard-deviation rv21 in its feature panel;
    # its separately saved process rv21 is RMS and is a different quantity.
    rv=np.log(close).diff().rolling(21,min_periods=15).std()*np.sqrt(252)
    reference=pd.Series(list(data['official'].index[:-1])+[data['official'].index[-1]],index=list(data['official'].index[1:])+[ctx.day])
    # The first original decision is later than the first observed cash day.
    d['trailing_vol']=reference.reindex(days).map(rv)
    breadth=pd.read_csv(root_for(17)/'official-stock-breadth.csv').set_index('day').allEQ_advance
    from research.nifty_forecast_v17.acquire import cash_frame
    for day in ctx.new_sessions:
        p=HOME/f'sources/{ctx.day}/cash-{day}.zip';a=cash_frame(p);a=a[a.series.eq('EQ')&a.close.gt(0)&a.open.gt(0)&a.previous_close.gt(0)&a.turnover.gt(0)].copy()
        r=np.log(a.close/a.previous_close);r=r.where(r.abs().le(.24));breadth.loc[day]=stats(r,a.turnover)['advance']
    d['allEQ_advance']=reference.reindex(days).map(breadth)
    columns=list(DOMESTIC[8:])
    for k in columns:d[k]=contribution[k].reindex(days)
    matched=original.index[original[list(DOMESTIC)].notna().any(axis=1)]
    for k in DOMESTIC:
        # Late frozen dates lacked scored V21 component laws originally. They
        # acquire new covariates now without changing any old scored value.
        ix=original.index[original[k].notna()] if k in columns else matched
        np.testing.assert_allclose(d.loc[ix,k],original.loc[ix,k],atol=5e-10,rtol=0,equal_nan=True,err_msg=k)
    # Original covariate representations are retained after numerical replay.
    for k in DOMESTIC:
        ix=original.index[original[k].notna()] if k in columns else original.index
        d.loc[ix,k]=original.loc[ix,k]
    if not np.isfinite(d.loc[ctx.day,list(DOMESTIC)].to_numpy(float)).all():raise RuntimeError('BLOCKED BY DATA: V22 domestic current source row incomplete')
    d.to_csv(HOME/'preparations'/ctx.day/'v22-domestic-inputs.csv')
    old=pd.read_csv(root_for(22)/'international-feature-panel.csv.gz');old=target_block(old,5);old=old[old.cohort.notna()].set_index('day')
    sigma=np.sqrt(np.log(close).diff().pow(2).rolling(21,min_periods=16).mean()).clip(.002,.13)
    sigma=reference.reindex(days).map(sigma)
    np.testing.assert_allclose(sigma.reindex(old.index),old.raw_daily_sigma,atol=3e-12,rtol=0,equal_nan=True)
    save_local('domestic-current-input-replay.json',dict(state='VERIFIED',decision=ctx.day,fields=list(DOMESTIC),historical_feature_rows=len(matched),sigma_rows=len(old),current=d.loc[ctx.day,list(DOMESTIC)].to_dict(),current_raw_daily_sigma=float(sigma.loc[ctx.day]),no_foreign_or_gift_approximation=True))
    return d,sigma

def prepare(ctx,data,base_laws,base_receipt,macro):
    output=HOME/'preparations'/ctx.day
    v21,v21_receipt=anchor_asymmetry(ctx,data,base_laws,base_receipt,macro)
    d,sigma=inputs(ctx,data,macro);all_days=d.index.to_numpy();position={day:i for i,day in enumerate(all_days)}
    models=[('anchor_asymmetry','parent_location_domestic_only',v21,'newly-matured-v21-asymmetry-laws.npz',v21_receipt['newly_matured_v21_parents']),
            ('omit_latest_21_training_origins','secondary_location_domestic_only',base_laws['omit_latest_21_training_origins'],'newly-matured-omitted-parent-laws.npz',base_receipt['newly_matured_omitted_parents'])]
    cases=pd.read_csv(root_for(22)/'protected-india-return-cases.csv.gz');out={'anchor_asymmetry':v21};states={};matured_v22=[];matured_laws=[]
    for original,name,parent,file,additional in models:
        old=cases[cases.horizon.eq(5)&cases.cutoff.eq('native_0910')&cases.model.eq(original)].set_index('day').sort_index()
        rows=old[['target_end','actual','mean']].copy()
        if additional:rows=pd.concat([rows,pd.DataFrame(additional).set_index('day')[['target_end','actual','mean']]]).sort_index()
        for day in [*[r['day'] for r in additional],ctx.day]:
            t=rows[(rows.index<day)&rows.target_end.lt(day)].iloc[-140:]
            truth=t.actual.to_numpy();mean=t['mean'].to_numpy();scaled=(truth-mean)/sigma.reindex(t.index).to_numpy(float)/np.sqrt(5)
            m=ridge_prediction(d.loc[t.index,list(DOMESTIC)].to_numpy(float),scaled,t.index.to_numpy(),1.25)
            fitted=float(m.predict(d.loc[[day],list(DOMESTIC)].to_numpy(float))[0,0]);bias=float(np.median(scaled))
            amount=float(np.clip(fitted-.45*bias,-.85,.85)*float(sigma.loc[day])*np.sqrt(5)*.50)
            if day==ctx.day:source=parent
            else:source=load_law(output/file,next(r['law_index'] for r in additional if r['day']==day))
            law=Law.build(np.expm1(np.log1p(source.atoms)+amount),source.weights)
            state=dict(day=day,model=name,training_days=t.index.tolist(),last_mature=t.target_end.max(),location_shift=amount,fit_fields=list(DOMESTIC),coefficients=m.beta.tolist() if hasattr(m,'beta') else str(type(m)),query=d.loc[day,list(DOMESTIC)].to_dict())
            if day==ctx.day:out[name]=law;states[name]=state
            elif original=='anchor_asymmetry':
                actual=float(rows.at[day,'actual']);matured_v22.append(state|dict(actual=actual,target_end=rows.at[day,'target_end'],mean=law.moments()[0],p=law.positive(),law_index=len(matured_laws)));matured_laws.append(law)
    # V23's location-only donor is the exact V18 corporate correction.
    parent=out['parent_location_domestic_only'];donor=base_laws['v18_corporate_native'];loc,_,_=logshape(parent);donor_loc,_,_=logshape(donor)
    out['component_location_only']=parent.transform(location=loc+.4*np.clip(donor_loc-loc,-.03,.03))
    exact_law_store(output/'v21-v22-v23-domestic-laws.npz',list(out.values()))
    if matured_laws:exact_law_store(output/'newly-matured-v22-domestic-laws.npz',matured_laws)
    receipt=dict(state='VERIFIED',decision=ctx.day,classification='late current-data reconstruction; no issue',models=[dict(model=name,p=law.positive(),mean=law.moments()[0],variance=law.moments()[1],law_index=i) for i,(name,law) in enumerate(out.items())],fitted_states=states,newly_matured_v22_parents=matured_v22,
                 remaining={'secondary_location_beyond_gift':'BLOCKED BY DATA: exact current international transfer and GIFT feature vector unavailable','residual_worst_environment':'BLOCKED BY DATA: full17-input V23 origin-known row awaits exact GIFT/expected-gap/foreign dispersion/option term clocks'},new_issues=0)
    save_local('domestic-current-generation.json',receipt);(output/'v21-v22-v23-domestic-receipt.json').write_text(json.dumps(receipt,indent=2,default=str),encoding='utf-8')
    return out,receipt
