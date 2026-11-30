"""Small chronological schedule/position interaction study; no event outcomes as inputs."""
import gzip
from .common import *
from research.nifty_forecast_v25.models import ridge_fit,apply
from research.nifty_forecast_v25.native_core import sessions
from research.nifty_forecast_v24.laws import Law,score,sign_projection
from research.nifty_forecast_v24.evidence import block_intervals
from research.nifty_forecast_v24.calibration import auc

MODELS=['ordinary_calendar','ordinary_position','schedule_additive','schedule_position_interaction']

def sources():
    v18=root_for(18);v12=root_for(12)
    policy=pd.read_csv(v18/'policy-schedule.csv');board=pd.read_csv(v18/'scheduled-board-results.csv.gz').sort_values('public_by').reset_index(drop=True)
    expiry=pd.read_csv(v12/'futures-observed.csv',index_col=0).reset_index(names='day').sort_values('day')
    f=pd.read_csv(V25/'database/daily-observations.csv')
    manifest=[]
    for path in [v18/'policy-schedule.csv',v18/'scheduled-board-results.csv.gz',v12/'futures-observed.csv',V25/'database/daily-observations.csv',ROOT/'research/nifty_forecast_v25/native_core.py',v18/'V18_EVENT_CALENDAR_AND_FORWARD_RISK.md']:
        manifest.append(dict(file=path.relative_to(ROOT).as_posix(),sha256=sha(path)))
    return f,policy,board,expiry,manifest

def exposures(f,policy,board,expiry):
    rows=[]
    for i,row in enumerate(f.itertuples()):
        day=row.day;cut=day+' 08:55:00';cal=sessions(day)
        if day not in cal:continue
        j=cal.index(day)
        for h in [5,21]:
            future=cal[j:j+h]
            if len(future)!=h:continue
            end=future[-1]
            eligible=board[board.public_by.le(cut)]
            revisions=eligible[eligible.revision.eq(1)&eligible.prior_scheduled.notna()]
            latest=eligible.drop_duplicates(['symbol','scheduled'],keep='last')
            if len(revisions):
                keys=pd.MultiIndex.from_arrays([latest.symbol,latest.scheduled]);old=pd.MultiIndex.from_arrays([revisions.symbol,revisions.prior_scheduled]);latest=latest[~keys.isin(old)]
            placed=latest[latest.cancelled.eq(0)&latest.scheduled.between(day,end)]
            known_policy=policy[policy.public_by.le(cut)&policy.scheduled_local.ge(cut)&policy.scheduled_local.le(end+' 15:30:00')]
            known_expiry=expiry[expiry.day.lt(day)]
            front=str(known_expiry.front_expiry.iloc[-1]) if len(known_expiry) else None
            near_expiry=float(front in future[:3]) if front and front>=day else np.nan
            expiry_in=float(day<=front<=end) if front and front>=day else np.nan
            policy_count=int(len(known_policy));earnings=int(placed.symbol.nunique())
            monthend=float(any(pd.Timestamp(t).month!=pd.Timestamp(future[k+1]).month for k,t in enumerate(future[:-1])) or pd.Timestamp(end).is_month_end)
            quarterend=float(any(pd.Timestamp(t).quarter!=pd.Timestamp(future[k+1]).quarter for k,t in enumerate(future[:-1])) or pd.Timestamp(end).is_quarter_end)
            gaps=np.diff(pd.to_datetime(future).values).astype('timedelta64[D]').astype(int)
            holiday=float(np.sum(np.maximum(gaps-3,0)))
            priorgap=float((pd.Timestamp(day)-pd.Timestamp(f.day.iloc[i-1])).days-1) if i else np.nan
            position=float(row.FII_index_futures_d21);concentration=float(getattr(row,'index_futures_detail_hhi_z',np.nan))
            rows.append(dict(day=day,horizon=h,cutoff=cut,announced_horizon_end=end,actual_horizon_end=f.day.iloc[i+h-1] if i+h<=len(f) else None,announced_vs_realized_end_match=(end==f.day.iloc[i+h-1]) if i+h<=len(f) else None,
                month_end=monthend,quarter_end=quarterend,holiday_gap=holiday,prior_gap=priorgap,position=position,concentration=concentration,
                fed_count=int(known_policy.family.eq('FED').sum()),rbi_count=int(known_policy.family.eq('RBI').sum()),policy_count=policy_count,earnings_log=np.log1p(earnings),earnings_issuers=earnings,expiry_in_window=expiry_in,expiry_near3=near_expiry,
                roll_previous=float(known_expiry.roll_event.iloc[-1]) if len(known_expiry) else np.nan,
                policy_position=policy_count*position,earnings_position=np.log1p(earnings)*position,expiry_position=near_expiry*position,holiday_position=holiday*position,
                latest_notice_publication=placed.public_by.max() if len(placed) else None,latest_policy_publication=known_policy.public_by.max() if len(known_policy) else None,expiry_source_day=known_expiry.day.iloc[-1] if len(known_expiry) else None))
    return pd.DataFrame(rows)

def fields(name):
    ordinary=['month_end','quarter_end','holiday_gap','prior_gap']
    pos=ordinary+['position','concentration']
    scheduled=pos+['policy_count','earnings_log','expiry_near3','roll_previous']
    return {'ordinary_calendar':ordinary,'ordinary_position':pos,'schedule_additive':scheduled,'schedule_position_interaction':scheduled+['policy_position','earnings_position','expiry_position','holiday_position']}[name]

def original_book():
    q=pd.read_csv(V25/'reproduction/benchmark-cases.csv.gz')
    q=q[((q.horizon==5)&q.model.eq('V23_direction'))|((q.horizon==21)&q.model.eq('V23_sign'))].sort_values(['horizon','day']).reset_index(drop=True)
    with np.load(V25/'reproduction/benchmark-laws.npz') as z:a,w,o=[z[k] for k in ['atoms','weights','offsets']]
    laws=[Law(a[o[r.law]:o[r.law+1]],w[o[r.law]:o[r.law+1]]) for r in q.itertuples()]
    return q,laws

def fit_panel(f,exposure):
    parents,oldlaws=original_book();parent_index={(r.day,r.horizon):k for k,r in enumerate(parents.itertuples())};rows=[];events=[];laws=[];states=[]
    indexed=exposure.set_index(['day','horizon']);returns=f.daily_log.to_numpy();position={d:i for i,d in enumerate(f.day)}
    for h in [5,21]:
        q=parents[parents.horizon.eq(h)].copy().sort_values('day');x=indexed.loc[[(d,h) for d in q.day]].reset_index()
        ii=np.array([position[d] for d in q.day]);cum=np.array([returns[i:i+h].sum() for i in ii]);absum=np.array([abs(returns[i:i+h]).sum() for i in ii]);eff=np.divide(abs(cum),absum,out=np.zeros(len(cum)),where=absum>1e-14)
        targets=dict(high_efficiency=eff>=.5,persistent_up=(eff>=.5)&(cum>0),persistent_down=(eff>=.5)&(cum<0))
        for i,r in enumerate(q.itertuples()):
            cutoff=int(pd.Timestamp(r.day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value)
            tr=np.flatnonzero((q.mature_ns.to_numpy()<cutoff)&(np.arange(len(q))<i))[-126:]
            parent=oldlaws[parent_index[r.day,h]]
            for name in ['protected_parent']+MODELS:
                model=None;delta=0.;columns=[]
                if name!='protected_parent' and len(tr)>=34:
                    columns=fields(name);design=x[columns].to_numpy(float);response=q.actual.gt(0).to_numpy(float)-q.p.to_numpy()
                    model=ridge_fit(design[tr],response[tr],125);delta=.5*float(np.clip(apply(model,design[i]),-.1,.1))
                law,status=sign_projection(parent,float(np.clip(parent.positive()+delta,.01,.99))) if name!='protected_parent' else (parent,'unchanged')
                rows.append(dict(day=r.day,horizon=h,target=r.target,cohort=r.cohort,clock='native_0910',model=name,law=len(laws),active=model is not None,n_train=len(tr),last_training_maturity=int(q.mature_ns.iloc[tr].max()) if len(tr) else None,projection_status=status,**score(law,float(r.actual),h)));laws.append(law)
                if name!='protected_parent':
                    states.append(dict(day=r.day,horizon=h,model=name,target='endpoint_parent_residual',columns=columns,training_days=q.day.iloc[tr].tolist(),fitted=model,delta=delta))
                    for target,y in targets.items():
                        freq=(float(y[tr].sum())+1)/(len(tr)+2) if len(tr) else .5
                        fit=None;p=freq
                        if len(tr)>=34:
                            columns=fields(name);design=x[columns].to_numpy(float);fit=ridge_fit(design[tr],y[tr].astype(float)-freq,125)
                            p=float(np.clip(freq+.5*apply(fit,design[i]),.01,.99))
                        actual=bool(y[i]);events.append(dict(day=r.day,horizon=h,target=r.target,cohort=r.cohort,model=name,event=target,n_train=len(tr),p=p,actual=actual,brier=(p-actual)**2,log_loss=-np.log(p if actual else 1-p)))
                        states.append(dict(day=r.day,horizon=h,model=name,target=target,columns=fields(name),training_days=q.day.iloc[tr].tolist(),fitted=fit,p=p,baseline_frequency=freq))
    return pd.DataFrame(rows),laws,pd.DataFrame(events),states

def summarize(cases,event):
    rows=[];bounds=[]
    for (h,name),g in cases.groupby(['horizon','model']):
        for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')])]:
            rows.append(dict(horizon=h,model=name,scope=scope,n=len(t),active=int(t.active.sum()),brier=float(t.brier.mean()),crps=float(t.crps.mean()),auc=auc(t.p.to_numpy(),t.actual.gt(0).to_numpy()),accuracy=float((t.p.ge(.5)==t.actual.gt(0)).mean()),log_loss=float(t.log_loss.mean()),coverage80=float(t.cover80.mean()),width80=float(t.width80.mean())))
    for h,g in cases.groupby('horizon'):
        for metric in ['brier','crps']:
            m=g.pivot(index='day',columns='model',values=metric).sort_index()
            for reference in ['protected_parent','ordinary_position','schedule_additive']:
                names=[n for n in MODELS if n!=reference]
                for block in [21,42]:
                    ci=block_intervals(m[reference].to_numpy()[:,None]-m[names].to_numpy(),block,SEED+h+block)
                    ci['model']=names;ci['horizon']=h;ci['metric']=metric;ci['reference']=reference;bounds.append(ci)
    summary=pd.DataFrame(rows);write('scheduled/endpoint-summary.csv',summary);write('scheduled/paired-family-intervals.csv',pd.concat(bounds,ignore_index=True))
    e=event.groupby(['horizon','event','model'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),log_loss=('log_loss','mean'),predicted=('p','mean'),actual_rate=('actual','mean'))
    write('scheduled/persistence-summary.csv',e)
    return summary,e

def mdtable(f):
    return '| '+' | '.join(f.columns)+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(f'{v:.6f}' if isinstance(v,(float,np.floating)) else str(v) for v in row)+' |' for row in f.itertuples(index=False,name=None))

def main():
    if (OUT/'scheduled/endpoint-cases.csv.gz').exists():raise RuntimeError('Preserve completed scheduled study')
    f,p,b,e,manifest=sources();x=exposures(f,p,b,e)
    save('scheduled/registration.json',dict(recorded_before_fits_utc=now(),parent_hypothesis='H09',models={m:fields(m) for m in MODELS},penalty=125,intercept_penalty=25,training='Earlier original-parent outcomes matured before08:55;rolling126,min34;identity warmup.',correction='Half-shrunk residual correction, raw correction bounded±.1, final delta bounded±.05; complete parent law sign projection.',persistence='Fixed efficiency>=.5, separate positive/negative terminal directions. Marginal probabilities, not claimed as one joint event law.',sources=manifest))
    write('scheduled/asof-schedule-features.csv.gz',x)
    cases,laws,event,states=fit_panel(f,x);write('scheduled/endpoint-cases.csv.gz',cases);write('scheduled/persistence-cases.csv.gz',event)
    n=np.array([len(l.atoms) for l in laws]);np.savez_compressed(OUT/'scheduled/endpoint-laws.npz',atoms=np.concatenate([l.atoms for l in laws]),weights=np.concatenate([l.weights for l in laws]),offsets=np.r_[0,n.cumsum()])
    with gzip.open(OUT/'scheduled/fitted-states.json.gz','wt',encoding='utf-8') as handle:json.dump(clean(states),handle,allow_nan=False)
    summary,ev=summarize(cases,event)
    # Publication poisoning tests isolate what the source builder is allowed to see.
    day='2026-01-05';before=x[x.day.eq(day)].reset_index(drop=True)
    pp=p.copy();pp.loc[len(pp)]=dict(family='RBI',public_by='2026-11-18 00:00:00',scheduled_local='2026-01-06 10:00:00',date='2026-01-06',precision='future-publication poison',source='synthetic sentinel')
    bb=b.copy();poison=bb.iloc[-1].copy();poison['public_by']='2026-11-18 00:00:00';poison['scheduled']='2026-01-06';bb.loc[len(bb)]=poison
    after=exposures(f[f.day.le(day)].copy(),pp,bb,e);after=after[after.day.eq(day)].reset_index(drop=True)
    compare=[c for c in before if c not in ['actual_horizon_end','announced_vs_realized_end_match']]
    pd.testing.assert_frame_equal(before[compare],after[compare])
    max_notice=x.latest_notice_publication.dropna();assert (x.loc[max_notice.index,'latest_notice_publication']<=x.loc[max_notice.index,'cutoff']).all()
    ok=x.expiry_source_day.notna();assert x.loc[ok,'expiry_source_day'].lt(x.loc[ok,'day']).all()
    save('scheduled/verification.json',dict(recorded_at_utc=now(),feature_rows=len(x),board_notices=len(b),policy_rows=len(p),endpoint_laws=len(cases),persistence_cases=len(event),future_publication_poisoning='passed',notice_publication_guard='passed',prior_expiry_source_guard='passed',announced_end_mismatches=int(x.announced_vs_realized_end_match.eq(False).sum()),sources=manifest))
    body=f'''The small scheduled-structure track did not assume institutional flows or forecast event outcomes. Four fixed regularized designs compare ordinary calendar controls, calendar plus positioning, additive announced schedules, and four explicit schedule×position interactions. Endpoint corrections preserve all265 weekly/217 monthly origins and their complete protected V23 laws; the first insufficient-history cases remain exact parent fallbacks. This is exposed-history research, not a new independent test.

{mdtable(summary[summary.scope.eq('combined')][['horizon','model','n','active','brier','crps','auc','coverage80']])}

The scheduled corpus preserves{len(b)} exchange earnings-board records with the original publication-delay guards, revisions and cancellations. Dated policy metadata includes{len(p)} RBI/Fed schedule rows; the pre-2025 Fed publication is a calendar announcement, never a pre-2025 market observation or fitted state. Only schedules public by the08:55 snapshot enter; timed policy statements must occur by the final target's15:30NSEclose, while date-only board meetings are labeled scheduled-date overlaps rather than precise result-release impacts. Current facts about expiry weekdays are never imposed retrospectively: front expiry/roll comes from the strictly earlier recorded exchange contract state. V26 improves V18's business-weekday end approximation by using the as-announced exchange-session calendar, while retaining the original realized evaluation target separately. There are{int(x.announced_vs_realized_end_match.eq(False).sum())} announced-versus-final target-end differences in the full feature grid, explicitly recorded; no future calendar amendment is inserted at origin. The initial endday23:59policy-window implementation and its results are withdrawn and preserved under scheduled-first-pass-endday-policy-hours; correcting the target-close cutoff does not change model designs,penalties or search scope.

Directional persistence is a distinct marginal outcome: efficiency≥0.5, with separate upward/downward terminal signs. These probabilities do not claim a coherent joint path law or establish the direction of an otherwise forecast persistent trend.

{mdtable(ev)}

V18 already tested schedule-conditioned risk and failed: weekly scheduled-risk expansion Brier0.158265 was worse than the protected IV/RV0.152707; monthly scheduled-risk Brier0.273720 was also weak. V26's incremental question is the schedule×position interaction and subsequent persistence, not the novelty of a calendar feature. All21/42-session dependent family intervals and earlier/later scores remain available; a favorable selected point estimate cannot remove the short two-year/11-monthly-disjoint-window limitation. Exact index-change announcement histories, actual passive rebalance quantities and full historical institutional roll-flow schedules remain unavailable. Generic index-review rules and known month/quarter boundaries do not establish the direction or size of flows. Annual seasonality is not searched.

[As-of features](scheduled/asof-schedule-features.csv.gz) · [Endpoint scores](scheduled/endpoint-summary.csv) · [Complete endpoint laws](scheduled/endpoint-laws.npz) · [Persistence scores](scheduled/persistence-summary.csv) · [Dependent intervals](scheduled/paired-family-intervals.csv) · [Fitted states](scheduled/fitted-states.json.gz) · [Source and guard verification](scheduled/verification.json).'''
    report(12,body)
    print('Scheduled track complete:',len(cases),'endpoint laws;',len(event),'persistence forecasts;',len(x),'asof rows.',flush=True)

if __name__=='__main__':main()
