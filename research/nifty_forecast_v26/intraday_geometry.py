"""Authentic minute-bar-close occupation and QV outcome companion; never a model input."""
import requests,sqlite3
from .common import *

SPECIAL={
 '2025-10-21':dict(start='13:45',end='14:45',minutes=60,circular='CMTR70319',published='2025-09-22',url='https://nsearchives.nseindia.com/content/circulars/CMTR70319.pdf'),
 '2026-11-08':dict(start='14:20',end='15:30',minutes=70,circular='CMTR76941',published='2026-10-19',url='https://nsearchives.nseindia.com/content/circulars/CMTR76941.pdf')}

def calendar_sources():
    records=[]
    for day,rule in SPECIAL.items():
        p=OUT/f'database/intraday-sources/{rule["circular"]}.pdf';p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():records.append(dict(day=day,file=p.relative_to(ROOT).as_posix(),sha256=sha(p),**rule));continue
        sent=now()
        try:
            r=requests.get(rule['url'],timeout=(7,20),headers={'User-Agent':'Mozilla/5.0'})
            if r.ok and r.content.startswith(b'%PDF'):
                p.write_bytes(r.content);records.append(dict(day=day,file=p.relative_to(ROOT).as_posix(),sha256=sha(p),requested_at_utc=sent,received_at_utc=now(),status=r.status_code,**rule))
            else:records.append(dict(day=day,file=None,requested_at_utc=sent,status=r.status_code,verified_primary_web_read=True,**rule))
        except requests.RequestException as error:records.append(dict(day=day,file=None,error=type(error).__name__,verified_primary_web_read=True,**rule))
    return records

def main():
    f=pd.read_csv(V25/'database/daily-observations.csv',index_col=0);assert len(f)==466 and f.index.min()==FIRST and f.index.max()==FREEZE
    source_files=sorted((root_for(13)/'sources/upstox').glob('nifty-1m-*.json'));rows=[];manifest=[]
    for k,p in enumerate(source_files):
        body=json.loads(p.read_text());candles=body.get('data',{}).get('candles',[])
        manifest.append(dict(source_id=k,file=p.relative_to(ROOT).as_posix(),sha256=sha(p),returned_candles=len(candles)))
        for row in candles:
            stamp=pd.Timestamp(row[0]);assert stamp.tzinfo is not None,'Naive minute timestamp'
            day=stamp.tz_convert('Asia/Kolkata').date().isoformat()
            if FIRST<=day<=FREEZE and day in f.index:rows.append((stamp.tz_convert('UTC').value,day,*map(float,row[1:5]),k))
    raw=pd.DataFrame(rows,columns=['start_utc_ns','day','open','high','low','close','source_id']).sort_values(['start_utc_ns','source_id'])
    raw['start_utc_ns']=raw.start_utc_ns.astype(np.int64)
    bad=raw.groupby('start_utc_ns')[['open','high','low','close']].nunique().max(axis=1).gt(1);conflicts=set(bad[bad].index)
    duplicate=raw[raw.duplicated('start_utc_ns',keep=False)];write('database/intraday-duplicate-source-rows.csv.gz',duplicate)
    quotes=raw.drop_duplicates('start_utc_ns',keep='first').copy();quotes['duplicate_count']=quotes.start_utc_ns.map(raw.groupby('start_utc_ns').size()).astype(np.int16)
    quotes['conflicting_source_values']=quotes.start_utc_ns.isin(conflicts)
    timestamp=pd.to_datetime(quotes.start_utc_ns,utc=True).dt.tz_convert('Asia/Kolkata');quotes['clock']=timestamp.dt.strftime('%H:%M');quotes['close_utc_ns']=quotes.start_utc_ns+60_000_000_000
    eligible=[]
    for row in quotes.itertuples():
        rule=SPECIAL.get(row.day,dict(start='09:15',end='15:30'));eligible.append(rule['start']<=row.clock<rule['end'] and not row.conflicting_source_values)
    quotes['eligible_session_clock']=eligible
    a=quotes[['open','high','low','close']].to_numpy();assert np.isfinite(a).all() and (a>0).all() and (a[:,1]>=a.max(axis=1)).all() and (a[:,2]<=a.min(axis=1)).all()
    np.savez_compressed(OUT/'database/intraday-minute-quotes.npz',start_utc_ns=quotes.start_utc_ns.to_numpy(np.int64),close_utc_ns=quotes.close_utc_ns.to_numpy(np.int64),days=quotes.day.to_numpy(dtype='U10'),ohlc=quotes[['open','high','low','close']].to_numpy(float),source_id=quotes.source_id.to_numpy(np.int16),duplicate_count=quotes.duplicate_count.to_numpy(np.int16),eligible=quotes.eligible_session_clock.to_numpy(bool),conflicting=quotes.conflicting_source_values.to_numpy(bool))
    day_rows=[];close_arrays={}
    for day,row in f.iterrows():
        q=quotes[quotes.day.eq(day)];valid=q[q.eligible_session_clock];rule=SPECIAL.get(day,dict(start='09:15',end='15:30',minutes=375))
        expected=pd.date_range(day+' '+rule['start'],day+' '+rule['end'],freq='min',inclusive='left',tz='Asia/Kolkata').tz_convert('UTC').as_unit('ns').asi8
        actual=valid.start_utc_ns.to_numpy();missing=np.setdiff1d(expected,actual);extra=np.setdiff1d(actual,expected)
        assert len(extra)==0
        close_arrays[day]=valid.close.to_numpy(float)
        day_rows.append(dict(day=day,session_kind='muhurat_special' if day in SPECIAL else 'regular_or_budget_session',expected_start=rule['start'],expected_end=rule['end'],expected_minutes=len(expected),raw_quotes=len(q),eligible_quotes=len(valid),outside_session_quotes=int((~q.eligible_session_clock&q.conflicting_source_values.eq(False)).sum()),conflicting_quotes=int(q.conflicting_source_values.sum()),missing_minutes=len(missing),quote_coverage=len(valid)/len(expected),complete=not len(missing) and not len(extra),first_observed_clock=q.clock.min() if len(q) else None,last_observed_clock=q.clock.max() if len(q) else None,eligible_first_clock=valid.clock.min() if len(valid) else None,eligible_last_clock=valid.clock.max() if len(valid) else None,missing_start_utc_ns=';'.join(str(x) for x in missing),source_ids=';'.join(map(str,sorted(q.source_id.unique()))),within_eligible_close_increment_qv=float(np.square(np.diff(np.log(valid.close.to_numpy(float)))).sum()) if len(valid)>=2 else None))
    daily=pd.DataFrame(day_rows).set_index('day');write('database/intraday-day-coverage.csv',daily,index=True)
    windows=[]
    for h in [5,21]:
        for i in range(1,len(f)-h+1):
            days=f.index[i:i+h];ref=float(f.previous_close.iloc[i]);v=np.concatenate([close_arrays[d] for d in days]);coverage=daily.loc[days];n=len(v)
            above=int((v>ref).sum());below=int((v<ref).sum());equal=int((v==ref).sum());assert above+below+equal==n
            complete=bool(coverage.complete.all());gap=f.overnight_log.iloc[i:i+h].to_numpy();one=f.intraday_rv_1.iloc[i:i+h].to_numpy();five=f.intraday_rv_5.iloc[i:i+h].to_numpy()
            row=dict(day=f.index[i],horizon=h,target=f.index[i+h-1],mature_ns=int(f.mature_ns.iloc[i+h-1]),origin_previous_official_close=ref,quote_count=n,expected_quote_count=int(coverage.expected_minutes.sum()),quote_coverage=n/coverage.expected_minutes.sum(),days_with_quotes=int(coverage.eligible_quotes.gt(0).sum()),complete_days=int(coverage.complete.sum()),missing_quote_days=int((~coverage.complete).sum()),missing_minutes=int(coverage.missing_minutes.sum()),conflicting_quotes=int(coverage.conflicting_quotes.sum()),outside_session_quotes=int(coverage.outside_session_quotes.sum()),special_sessions=int(coverage.session_kind.eq('muhurat_special').sum()),full_minute_coverage=complete,above_origin_quotes=above,below_origin_quotes=below,equal_origin_quotes=equal,observed_minute_close_fraction_above=above/n if n else None,observed_minute_close_fraction_below=below/n if n else None,observed_minute_close_fraction_equal=equal/n if n else None,complete_minute_fraction_above=above/n if n and complete else None,complete_minute_fraction_below=below/n if n and complete else None,
                v25_intraday_qv1_available_days=int(np.isfinite(one).sum()),v25_intraday_qv5_available_days=int(np.isfinite(five).sum()),v25_intraday_qv1_available_sum=float(np.nansum(one*one)) if np.isfinite(one).any() else None,v25_intraday_qv5_available_sum=float(np.nansum(five*five)) if np.isfinite(five).any() else None,v25_intraday_qv1_complete_sum=float(np.sum(one*one)) if np.isfinite(one).all() else None,v25_intraday_qv5_complete_sum=float(np.sum(five*five)) if np.isfinite(five).all() else None,overnight_squared_log_return_sum=float(np.sum(gap*gap)) if np.isfinite(gap).all() else None,within_eligible_close_increment_qv_sum=float(coverage.within_eligible_close_increment_qv.sum(min_count=h)))
            windows.append(row)
    result=pd.DataFrame(windows);assert len(result)==906 and result.groupby('horizon').size().to_dict()=={5:461,21:445}
    write('database/intraday-geometry-companion.csv.gz',result)
    with sqlite3.connect(OUT/'database/path-geometry.sqlite') as con:
        result.to_sql('intraday_geometry_outcomes',con,if_exists='replace',index=False);daily.reset_index().to_sql('intraday_quote_coverage',con,if_exists='replace',index=False)
    special_records=calendar_sources();summary=result.groupby('horizon',as_index=False).agg(windows=('day','size'),full_minute_windows=('full_minute_coverage','sum'),minimum_quote_coverage=('quote_coverage','min'),mean_quote_coverage=('quote_coverage','mean'),minimum_days_with_quotes=('days_with_quotes','min'))
    write('database/intraday-geometry-coverage-summary.csv',summary)
    save('database/intraday-geometry-receipt.json',dict(recorded_at_utc=now(),purpose='Future-outcome diagnostics only. No model input,trainingstate,H10source/preparationorpredecessorfilechanged.',historical_bounds=[FIRST,FREEZE],source_files=manifest,source_file_count=len(source_files),raw_quotes=len(raw),unique_quotes=len(quotes),duplicate_timestamp_rows=int(len(raw)-len(quotes)),conflicting_timestamps=len(conflicts),eligible_quotes=int(quotes.eligible_session_clock.sum()),excluded_outside_session_quotes=int((~quotes.eligible_session_clock&~quotes.conflicting_source_values).sum()),official_days=len(f),fully_covered_days=int(daily.complete.sum()),partial_days=daily[~daily.complete].reset_index().to_dict('records'),special_session_rules=special_records,special_day_coverage=daily.loc[list(SPECIAL)].reset_index().to_dict('records'),windows=summary.to_dict('records'),definition='Occupation is the fraction of eligible one-minute bar CLOSE index marks above/below the original origin previous official close across thewholewindow. It is a sampled occupation measure,not continuous tick-time occupation or intrabar ordering. Equal marks form a separate category. Missing minutes are not filled; available-quote fractions and strict fully-covered fractions are separately labeled.',clocks='Upstox candle timestamp is minuteSTART; associatedcloseclock=start+1minute. Ordinarycash-indexobservationclock09:15–15:30 excludesafterhours; special2025-10-21clock13:45–14:45(60minutes),2026-11-08clock14:20–15:30(70minutes),perprimaryNSEcapitalmarketcirculars. Someconstituentsenterclosingauctionin2026;indexmarksarenotclaimedexecutedcontinuous-tradingprices.',variance='V25intraday_rv_1 and_rv_5 aresquaredandsummed separatelywithavailabilitycounts; overnightlogreturn² retainedseparately. QV isnotannualizedclose-to-closeRMS. Ownwithin-sessioneligibleclose-incrementQV excludesovernightandisaseparateproxy. No claim theseaddtopathclosevariance,whichincludesaggregation/cross-terms.',sources_v25=[dict(file=(V25/'database/daily-observations.csv').relative_to(ROOT).as_posix(),sha256=sha(V25/'database/daily-observations.csv'))],core_preparation_sha256=sha(OUT/'database/preparation.joblib')))
    print('Intradaycompanion:',len(result),'windows;',len(raw),'raw/',int(quotes.eligible_session_clock.sum()),'eligibleminutecloses;',int(daily.complete.sum()),'completeofficialdays;',len(conflicts),'conflicts.',flush=True)

if __name__=='__main__':main()
