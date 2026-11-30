"""Authentic completed-minute clocks and exact archived endpoint laws."""
from .common import *
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import score

def lawbook(path):
    with np.load(path) as z:return tuple(z[k] for k in ['atoms','weights','offsets'])
def piece(book,k):
    a,w,o=book;k=int(k);return Law(a[o[k]:o[k+1]].copy(),w[o[k]:o[k+1]].copy())
def parents(h,clock='preauction_0855',model='protected_direction'):
    t=read_csv(V23/'v23-return-cases.csv.gz',float_precision='round_trip')
    e=t[t.horizon.eq(h)&t.clock.eq(clock)&t.model.eq(model)].sort_values('day').reset_index(drop=True)
    b=lawbook(V23/'v23-return-laws.npz');return e,[piece(b,k) for k in e.law]
def native(h):
    t=read_csv(V26/'reproduction/endpoint-cases.csv.gz',float_precision='round_trip');m='V23_direction' if h==5 else 'V23_sign'
    e=t[t.horizon.eq(h)&t.model.eq(m)].sort_values('day').reset_index(drop=True)
    b=lawbook(V26/'reproduction/endpoint-laws.npz');return e,[piece(b,k) for k in e.law]
def daily():return read_csv(V25/'database/daily-observations.csv',index_col=0,float_precision='round_trip')
def features(clock):return read_csv(OUT/'database/clock-snapshots.csv.gz').query('clock==@clock').set_index('day')

def build():
    assert (OUT/'registration.json').exists()
    if (OUT/'database/clock-snapshots.csv.gz').exists():raise RuntimeError('Preserve completed clock database')
    m=daily();n=len(m);assert n==466 and m.index.min()=='2025-01-01' and m.index.max()=='2026-11-17'
    z=np.load(V26/'database/intraday-minute-quotes.npz');row=[];availability=[];seg=[]
    glob=read_csv(V28/'database/features.csv',index_col=0)
    source='artifacts/nifty_forecast_v26/2026-11-26/run-001/database/intraday-minute-quotes.npz'
    history={c:[] for c in LATE}
    for i,day in enumerate(m.index):
        ids=np.flatnonzero((z['days']==day)&z['eligible']&~z['conflicting'])
        ids=ids[np.argsort(z['start_utc_ns'][ids])];start=z['start_utc_ns'][ids];close=z['close_utc_ns'][ids];px=z['ohlc'][ids]
        prev=float(m.previous_close.iloc[i]);sd=float(m.trailing_sigma.iloc[i]);op=float(m.open.iloc[i]);last=float(m.close.iloc[i]);prior=m.index[i-1] if i else None
        # Each clock row records availability even where no authentic current-session mark exists.
        for clock in CLOCKS:
            hh='08:55' if clock=='preauction_0855' else ('17:00' if clock=='previous_1700' else clock[:2]+':'+clock[2:])
            issue=stamp(prior if clock=='previous_1700' and prior else day,hh)
            s=dict(day=day,i=i,clock=clock,decision_ns=issue,previous_close=prev,official_open=op if clock in LATE else np.nan,
                mark=prev,known_move=0.,gap_z=np.nan,trend_z=np.nan,reversal_z=np.nan,log_rv_ratio=np.nan,prefix_rv=np.nan,prefix_high=np.nan,prefix_low=np.nan,
                n_bars=0,last_bar_close_ns=0,available=bool(i>0),reason='prior completed close; no current cash data',trailing_sigma=sd,
                prior_daily_return=float(m.prior_daily_return.iloc[i]),prior5=float(m.daily_log.iloc[max(1,i-5):i].sum()) if i>=6 else np.nan,
                GIFT=float(m.expected_gap.iloc[i]) if clock!='previous_1700' else np.nan,
                global_d1=float(glob.global_d1.loc[day]) if clock!='previous_1700' else np.nan,
                breadth=float(m.allEQ_advance.iloc[i]) if clock!='previous_1700' else np.nan,
                sector=float(m.domestic_rotation_finance.iloc[i]) if clock!='previous_1700' else np.nan,
                iv=float(m.iv_prev.iloc[i]) if clock!='previous_1700' else np.nan)
            if clock in LATE:
                cap=issue-60_000_000_000;use=np.flatnonzero((close<=cap)&(start>=stamp(day,'09:15')))
                expected=int((cap-stamp(day,'09:15'))//60_000_000_000)
                good=len(use)==expected and expected>0 and close[use[-1]]==cap
                s.update(available=bool(i>0 and good),reason='completed consecutive prefix' if good else 'missing/nonstandard-session prefix; unavailable',n_bars=len(use),expected_bars=expected,last_bar_close_ns=int(close[use[-1]]) if len(use) else 0)
                if good:
                    q=px[use];mark=float(q[-1,3]);high=float(q[:,1].max());low=float(q[:,2].min());r=np.diff(np.log(np.r_[q[0,0],q[:,3]]));rv=float(r@r)
                    hist=np.asarray(history[clock]);normal=float(np.median(hist[-60:])) if len(hist)>=20 else np.nan
                    s.update(mark=mark,known_move=np.log(mark/prev) if prev>0 else np.nan,gap_z=np.log(op/prev)/sd if sd>0 else np.nan,
                      trend_z=np.log(mark/op)/sd if sd>0 else np.nan,reversal_z=np.log(mark/np.sqrt(high*low))/sd if sd>0 else np.nan,
                      log_rv_ratio=np.log(max(rv,1e-10)/max(normal,1e-10)) if np.isfinite(normal) else np.nan,prefix_rv=rv,prefix_high=high,prefix_low=low,
                      first_bar_open=float(q[0,0]),normalizer_past_n=min(len(hist),60),normalizer_last_day=prior)
                    history[clock].append(rv)
            row.append(s)
            availability.append(dict(day=day,clock=clock,decision_ns=issue,source=source if clock in LATE else 'archived V23 same-clock law / completed official daily price',latest_source_ns=s['last_bar_close_ns'] if clock in LATE else (stamp(prior,'16:00') if prior else 0),buffer_seconds=60 if clock in LATE else 0,available=s['available'],reason=s['reason']))
        sr=dict(day=day,i=i,gap=np.log(op/prev) if prev>0 else np.nan,regular=np.log(last/op),overnight_next=float(m.overnight_log.iloc[i+1]) if i+1<n else np.nan,close_to_close=float(m.daily_log.iloc[i]))
        for minutes in [5,15,30,60]:
            use=np.flatnonzero((start>=stamp(day,'09:15'))&(close<=stamp(day,'09:15')+minutes*60_000_000_000))
            sr[f'first{minutes}']=float(np.log(px[use[-1],3]/op)) if len(use)==minutes else np.nan
            sr[f'first{minutes}_available_ns']=stamp(day,'09:15')+(minutes+1)*60_000_000_000
        seg.append(sr)
    f=pd.DataFrame(row);write('database/clock-snapshots.csv.gz',f);write('database/availability-casebook.csv.gz',pd.DataFrame(availability));write('database/opening-segments.csv',pd.DataFrame(seg))
    definitions=[]
    for col in f.columns:
        definitions.append(dict(feature=col,definition={'known_move':'log(last fully buffered minute close / prior official close)','gap_z':'log(officialopen / previousclose) / past21session SD','trend_z':'log(buffered mark / officialopen) / past SD','reversal_z':'log(mark / geometric mean of observed prefix high and low) / past SD','log_rv_ratio':'log(sum observed consecutive minute return² / median of prior60 same-clock prefix variances), min20prior sessions','breadth':'prior/as-of08:55 daily breadth; no current-session intraday update','global_d1':'existing V28 asof08:55 global equity1session feature','iv':'prior/asof08:55 implied volatility; no fresh intraday options','GIFT':'existing guarded08:55 expected gap, held unchanged intraday'}.get(col,'Clock metadata / exact existing V25 daily field / prefix price calculation; see data.py'),source=source if col in ['known_move','trend_z','reversal_z','log_rv_ratio','prefix_rv'] else 'V25 frozen daily observations / V28 frozen asof features',availability='Strictly as defined by decision_ns/source casebook',missing='Unobserved, never zero-filled outside training-only scaler'))
    write('database/feature-definitions.csv',pd.DataFrame(definitions))
    save('database/receipt.json',dict(created_utc=now(),sessions=n,clock_rows=len(f),eligible=f.groupby('clock').available.sum().to_dict(),minute_volume_available=False,VWAP_available=False,intraday_breadth_available=False,special_sessions='Morning/afternoon cash clocks unavailable if session not underway; no forward-fill',minute_source_sha256=sha(V26/'database/intraday-minute-quotes.npz'),price_note='Minute closing price is an intraday mark; official cash close remains target. Firstminuteopen may differ from official open.'))
    # Exact prior baseline arithmetic, including separate native-clock references.
    checks=[]
    for h in [5,21]:
        for c in ['previous_1700','preauction_0855']:
            e,laws=parents(h,c);errs=[]
            for a,b in zip(e.itertuples(),laws):
                sc=score(b,a.actual,h);errs.append(max(abs(sc[k]-getattr(a,k)) for k in ['p','brier','crps','mean']))
            checks.append(dict(horizon=h,clock=c,model='V23 archived protected_direction',n=len(e),brier=e.brier.mean(),crps=e.crps.mean(),max_replay_error=max(errs)))
        e,laws=native(h);checks.append(dict(horizon=h,clock='native_0910',model='V23 native direction winner',n=len(e),brier=e.brier.mean(),crps=e.crps.mean(),max_replay_error=max(abs(score(l,a.actual,h)['crps']-a.crps) for a,l in zip(e.itertuples(),laws))))
    g=read_csv(ROOT/'artifacts/nifty_forecast_v18/2026-11-25/run-001/opening-exact-replay.csv')
    write('audit/opening-exact-replay.csv',g)
    save('audit/opening-replay-receipt.json',dict(n=len(g),clock='08:55',target='same-session official opening gap',cohorts=g.groupby('cohort').size().to_dict(),first=g.day.min(),last=g.day.max(),brier=float(np.mean((g.p_up-(g.actual>0))**2)),accuracy=float(np.mean((g.p_up>=.5)==(g.actual>0))),max_brier_error=float(abs((g.p_up-(g.actual>0))**2-g.brier).max()),not_weekly_monthly=True))
    write('audit/exact-parent-replay.csv',pd.DataFrame(checks));print('Clock database built',f.groupby('clock').available.sum().to_dict(),flush=True)

if __name__=='__main__':build()
