"""Historical replay output contract, scenario resolution and donor recipes."""
from .scenarios import *

def run():
    index=read(OUT/'scenarios/index.csv');z=np.load(OUT/'scenarios/laws.npz');names=z['columns'].tolist();pan=read(OUT/'database/panel.csv.gz');targets=read(OUT/'database/targets.csv');m=read(prior(25)/'database/daily-observations.csv',index_col=0);p=np.load(OUT/'database/authentic-minute-paths.npz');pbook=dict(zip(p['days'],p['ohlc']));av=read(OUT/'database/availability.csv.gz');qs=[.05,.1,.25,.5,.75,.9,.95];records=[];numerics=[]
    schema={'$schema':'https://json-schema.org/draft/2020-12/schema','title':'V33 historical research daily distribution','type':'object','required':['metadata','opening','direction','prices','risk','behavior','research_explanation'],'properties':{'metadata':{'type':'object','required':['forecast_date','issue_timestamp','information_cutoff','target','model_id','reference_price','historical_replay']},'opening':{'type':'object'},'direction':{'type':'object'},'prices':{'type':'object'},'risk':{'type':'object'},'behavior':{'type':'object'},'research_explanation':{'type':'object'}},'additionalProperties':False}
    save('examples/forecast-schema.json',schema)
    perf=read(OUT/'scenarios/scores.csv.gz')
    for c in CORE:
      x=pan[pan.clock.eq(c)].sort_values('i').reset_index(drop=True);y=yframe(x,targets);r=index[(index.clock==c)&index.model.eq('selected_joint')&index.day.gt(DEV_END)].sort_values('day');chosen=r.iloc[np.linspace(0,len(r)-1,3,dtype=int)]
      for row in chosen.itertuples():
        vals=z['atoms'][row.law];get=lambda key:vals[:,names.index(key)];s=x.iloc[row.i];day=row.day;source=av[(av.day==day)&(av.clock==c)];base=float(m.previous_close.iloc[row.i]);intra=c in INTRA
        def qprice(key):return {str(q):float(base*np.exp(v)) for q,v in zip(qs,np.quantile(get(key),qs))}
        prior_perf=perf[(perf.day<day)&perf.clock.eq(c)&perf.model.eq('selected_joint')&perf.target.eq('daily')];groupreg=json.loads((OUT/'candidate-registration.json').read_text());groups=groupreg['nominated'];result=simulate(x,y,row.i,'selected_joint',m,pbook);rec=result[1];state=rec['states'].get('location',{});contrib={}
        if 'coef' in state:
          cs=state['cols'];active=state['active'];a=x.reindex(columns=cs).iloc[row.i].to_numpy(float)[active];v=np.clip((np.where(np.isfinite(a),a,state['median'])-state['center'])/state['sd'],-5,5);v=v*np.asarray(state['coef'])[1:]
          for k,t in zip(active,v):
            feature=cs[k];g=next((g for g,fs in GROUPS.items() if feature in fs),'price/GIFT/prefix_control');contrib[g]=contrib.get(g,0)+float(abs(t))
        out=dict(metadata=dict(forecast_date=day,issue_timestamp=pd.Timestamp(s.decision_ns,tz='UTC').isoformat(),information_cutoff=pd.Timestamp(s.decision_ns,tz='UTC').isoformat(),target='Same-session daily joint OHLC and component outcomes; remaining suffix where intraday',model_id='V33_selected_joint_secondary',reference_price=base,current_reference_price=float(s.mark),historical_replay=True,operational_issue=False,source_freshness=[dict(source=t.source,available_timestamp=pd.Timestamp(t.available_ns,tz='UTC').isoformat() if t.available_ns>0 else None,eligible=bool(t.eligible),age_minutes=(s.decision_ns-t.available_ns)/60e9 if t.available_ns>0 else None) for t in source.itertuples()],missing_inputs=[col for col in columns(x,sum(groups.values(),[])) if pd.isna(s[col])]),
          opening=dict(expected_gap=float(get('gap').mean()),median_open=base*float(np.exp(np.median(get('open_log')))),probability_up=float(np.mean(get('gap')>0)),probability_down=float(np.mean(get('gap')<0)),price_quantiles=qprice('open_log'),already_observed=intra),
          direction=dict(probability_close_above_previous=float(np.mean(get('daily')>0)),probability_close_above_open=float(np.mean(get('regular')>0)),probability_positive_remaining=float(np.mean(get('remaining')>0)) if intra else None),
          prices=dict(expected_close=base*float(np.mean(np.exp(get('close_log')))),median_close=base*float(np.exp(np.median(get('close_log')))),close_quantiles=qprice('close_log'),high_quantiles=qprice('high_log'),low_quantiles=qprice('low_log')),
          risk=dict(expected_annualized_regular_realized_vol=float(get('realized_vol').mean()),regular_realized_vol_intervals=np.quantile(get('realized_vol'),[.05,.1,.5,.9,.95]),expected_log_range=float(get('range').mean()),drawdown_close_grid_quantiles=np.quantile(get('drawdown'),qs),overnight_variance_mean=float(get('overnight_variance').mean()),barriers=[dict(threshold=b,up=float(np.mean(get('high_prev')>=b)),down=float(np.mean(get('low_prev')<=-b)),already_up=bool(intra and s.prefix_high/base-1>=b),already_down=bool(intra and s.prefix_low/base-1<=-b)) for b in BARRIERS]),
          behavior={k:float(get(k).mean()) for k in ['trend','range_bound','reversal','gap_continuation','gap_reversal']},
          research_explanation=dict(nominated_group_sets=groups,most_influential_location_groups_by_absolute_standardized_contribution=dict(sorted(contrib.items(),key=lambda q:-q[1])),importance_is_causal=False,group_agreement=dict(GIFT_signal=float(s.gift_latest) if pd.notna(s.gift_latest) else None,prior_cash_momentum=float(s.price_r5),observed_prefix=float(s.prefix_rth)),past_only_replay_daily_performance=dict(n=len(prior_perf),brier=float(prior_perf.brier.mean()) if len(prior_perf) else None,crps=float(prior_perf.crps.mean()) if len(prior_perf) else None),limitations=['Research-exposed history, no prospective validation.','Highlow geometry envelopes do not assert first-touch order.','Unavailable old delivery receipts replaced with explicit conservative source buffers.','Probabilities may remain miscalibrated; model not promoted.']))
        records.append(out);save(f'examples/{day}-{c}.json',out)
      # Fixed six historical dates for numerical sensitivity, selected by ordinal only.
      for row in r.iloc[np.linspace(0,len(r)-1,6,dtype=int)].itertuples():
        for N in [128,256,512,1024]:
          law,_=simulate(x,y,row.i,'selected_joint',m,pbook,N);act=actuals(x,y,row.i,pbook[row.day],m)
          for key in ['daily','remaining','realized_vol','range','drawdown']:
            if key not in act:continue
            sc=score(law[key],act[key],row.i);numerics.append(dict(day=row.day,clock=c,scenarios=N,target=key,crps=sc['crps'],mean=sc['mean'],p_up=sc['p_up']))
    write('audit/scenario-resolution.csv',pd.DataFrame(numerics));save('examples/receipt.json',dict(historical_examples=len(records),first=min(r['metadata']['forecast_date'] for r in records),last=max(r['metadata']['forecast_date'] for r in records),new_operational_forecasts=0,past_only_performance=True,resolution_cases=len(numerics)));print('Historical schema/examples and scenario resolution completed',flush=True)
if __name__=='__main__':run()
