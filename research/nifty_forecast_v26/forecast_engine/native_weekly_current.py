"""Date-aware corporate covariates and exact weekly residual generation.

Reuses original event-feature mathematics on dated sources. Newly generated
covariates do not require the future target return to have been observed.
"""
import ast,inspect,sqlite3,gzip,io,time
from collections import Counter
from datetime import timedelta
from urllib.parse import urlencode
from zipfile import ZipFile
import requests
from .common import *
from .native_weekly import HOME,save_local,write_local,store,v20_replay
from .native_weekly_sources import acquire_corporate
from research.nifty_forecast_v18 import inventory,aggregate,events
from research.nifty_forecast_v18.common import RELEASE_DELAY

def get(url,path,kind):
    receipt_path=path.with_suffix(path.suffix+'.receipt.json')
    if path.exists() and receipt_path.exists():return json.loads(receipt_path.read_text())
    rec=dict(url=url,sent_at_utc=now())
    try:
        r=requests.get(url,headers={'User-Agent':'Mozilla/5.0','Accept':'application/json,text/csv,*/*','Referer':'https://www.nseindia.in/'},timeout=(7,18))
        rec.update(status=r.status_code,received_at_utc=now(),server_date=r.headers.get('Date'))
        if r.ok:
            if kind=='json':r.json()
            if kind=='zip' and not r.content.startswith(b'PK'):raise ValueError('Not ZIP')
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(gzip.compress(r.content,mtime=0) if path.suffix=='.gz' else r.content)
            rec.update(file=str(path.relative_to(ROOT)),sha256=sha(path))
    except (ValueError,requests.RequestException) as e:rec['error']=type(e).__name__
    receipt_path.parent.mkdir(parents=True,exist_ok=True);receipt_path.write_text(json.dumps(rec,indent=2),encoding='utf-8');time.sleep(.3)
    return rec

def deduplicate(frame):
    seen={};episodes={};periods={};representatives=[];duplicates=[];reasons=[]
    import hashlib
    for r in frame.itertuples(index=False):
        identity=r.symbol or r.isin or r.company;why='';source=None;strong=[]
        if r.source_sequence and r.source_sequence not in ('0','-1'):strong.append(('exchange_sequence',identity,r.source_sequence))
        if r.attachment:strong.append(('identical_attachment',identity,r.attachment.lower().split('?',1)[0]))
        for key in strong:
            if key in seen:why=key[0];source=seen[key];break
        if source is None and r.summary and r.release and len(r.summary)>30:
            digest=hashlib.blake2s(r.summary.lower().encode(),digest_size=12).hexdigest();key=(identity,r.family,digest);previous=episodes.get(key);hour=pd.Timestamp(r.release).to_pydatetime()
            if previous and hour-previous[0]<=timedelta(hours=36):why='same_summary_within_36h';source=previous[1]
            elif r.eligible:episodes[key]=(hour,r.record_id)
        if source is None and r.eligible and r.family=='earnings' and r.report_period and not r.revised:
            key=(identity,r.report_period);previous=periods.get(key)
            if previous:why='additional_publication_same_earnings_period';source=previous
            else:periods[key]=r.record_id
        if r.eligible:
            for key in strong:seen.setdefault(key,source or r.record_id)
        representatives.append(source or r.record_id);duplicates.append(int(source is not None));reasons.append(why)
    return frame.assign(episode_id=representatives,duplicate=duplicates,duplicate_reason=reasons)

def corporate_arrivals(ctx):
    acquire_corporate(ctx.day,ctx.completed_session)
    home=HOME/'sources'/ctx.day
    listing=home/'integrated-complete.json.gz'
    if not listing.exists():
        url='https://www.nseindia.in/api/integrated-filing-results?'+urlencode(dict(index='equities',from_date=(pd.Timestamp(FREEZE)+pd.Timedelta(days=1)).strftime('%d-%m-%Y'),to_date=pd.Timestamp(ctx.day).strftime('%d-%m-%Y'),size=1000,page=0))
        get(url,listing,'json')
    obj=json.loads(gzip.decompress(listing.read_bytes()))
    if len(obj.get('data',[]))!=obj.get('totalCount'):raise RuntimeError('BLOCKED BY DATA: structured-results listing truncated')
    h18=root_for(18);seed=pd.read_csv(h18/'issuer-seed.csv');names=set(seed.stock)
    financial=pd.read_csv(h18/'primary-fundamental-events.csv.gz')
    # This exact original model admits the first reporting-period arrival; later
    # amendments were retained in inventory but not substituted for that event.
    known=set(zip(financial.symbol,financial.quarter_end));unknown=[];revisions=[]
    from research.nifty_forecast_v18.fundamentals import one_day,time_value,midnight_options
    for r in obj['data']:
        if r['symbol'] not in set(seed.head(160).stock):continue
        date=time_value(r.get('creation_Date'));quarter=one_day(r.get('qe_Date'))
        if date is None or date+timedelta(minutes=RELEASE_DELAY)>pd.Timestamp(ctx.information_cutoff).tz_localize(None).to_pydatetime():continue
        if (r['symbol'],quarter) not in known:unknown.append(dict(symbol=r['symbol'],quarter_end=quarter,release=str(date)))
        else:revisions.append(dict(symbol=r['symbol'],quarter_end=quarter,sequence=r.get('seq_Id'),release=str(date)))
    save_local('current-structured-coverage.json',dict(decision=ctx.day,returned=len(obj['data']),reported_total=obj['totalCount'],known_period_amendments=revisions,new_primary_periods=unknown))
    if unknown:raise RuntimeError('BLOCKED BY DATA: new primary financial periods require original context parser: '+str(unknown))
    with sqlite3.connect('file:'+str(h18/'corporate-information.sqlite')+'?mode=ro',uri=True) as db:
        old=pd.read_sql_query('SELECT * FROM announcements',db)
    old=old[old.symbol.isin(names)].copy()
    # Preserve the predecessor's missing-period representation. Its duplicate
    # rule treated pandas NaN as a shared unknown-period key; replacing it with
    # an empty string would change430 original earnings representatives.
    prior=deduplicate(old.sort_values(['release','record_id'],na_position='last').fillna({'source_sequence':'','attachment':'','summary':''}))
    frozen=pd.read_csv(h18/'issuer-events.csv.gz')
    reconstructed=prior[prior.eligible.notna()&prior.duplicate.eq(0)]
    assert set(reconstructed.record_id)==set(frozen.record_id),'Original announcement deduplication failed'
    raw=json.loads(gzip.decompress((home/'announcements.json.gz').read_bytes()));rows=[]
    bound=pd.Timestamp(ctx.information_cutoff).tz_localize(None)
    for i,r in enumerate(raw):
        symbol=inventory.clean(r.get('symbol'));release=inventory.time_value(r.get('exchdisstime'));filed=inventory.time_value(r.get('an_dt'))
        if symbol not in names or release is None or release.date().isoformat()<=FREEZE or (filed is not None and release<filed):continue
        eligible=release+timedelta(minutes=RELEASE_DELAY)
        if pd.Timestamp(eligible)>bound:continue
        subject=inventory.clean(r.get('desc'));text=inventory.clean(r.get('attchmntText'));industry=inventory.clean(r.get('smIndustry'))
        rows.append(dict(record_id=f'v25:{ctx.day}:{i:06d}',symbol=symbol,isin=inventory.clean(r.get('sm_isin')),company=inventory.clean(r.get('sm_name')),industry=industry,sector=inventory.sector(industry),
            source_sequence=inventory.clean(r.get('seq_id')),filed=filed.isoformat(sep=' ') if filed else None,release=release.isoformat(sep=' '),eligible=eligible.isoformat(sep=' '),subject=subject,summary=text,
            attachment=inventory.clean(r.get('attchmntFile')),publication_bucket='before_open' if release.strftime('%H:%M')<'09:15' else 'during_session' if release.strftime('%H:%M')<'15:30' else 'after_close',**inventory.classify(subject,text)))
    joined=pd.concat([old,pd.DataFrame(rows)],ignore_index=True).sort_values(['release','record_id'],na_position='last').fillna({'source_sequence':'','attachment':'','summary':''})
    joined=deduplicate(joined);usable=joined[joined.eligible.notna()&joined.duplicate.eq(0)].copy()
    assert set(usable[usable.eligible.str[:10].le(FREEZE)].record_id)==set(frozen.record_id)
    write_local('current-issuer-events.csv.gz',usable[frozen.columns]);save_local('current-announcement-receipt.json',dict(decision=ctx.day,raw_rows=len(raw),seed_rows=len(rows),nonduplicate_seed_arrivals=int(usable.eligible.str[:10].gt(FREEZE).sum()),frozen_representatives_replayed=len(frozen),source_hash=sha(home/'announcements.json.gz'),information_cutoff=ctx.information_cutoff))
    return usable[frozen.columns],financial

def stock_market(ctx,data):
    h18=root_for(18);h17=root_for(17);seed=pd.read_csv(h18/'issuer-seed.csv').stock.tolist();columns=['day','stock','isin','open','close','previous_close','turnover','volume']
    old=pd.concat([pd.read_csv(h17/'official-equity-daily.csv.gz',usecols=columns),pd.read_csv(h18/'supplementary-equity-cash.csv.gz',usecols=columns)],ignore_index=True)
    additions=[];receipts=[]
    from research.nifty_forecast_v17.acquire import cash_frame
    for day in ctx.new_sessions:
        path=HOME/f'sources/{ctx.day}/cash-{day}.zip';url='https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_'+day.replace('-','')+'_F_0000.csv.zip'
        rec=get(url,path,'zip');receipts.append(rec)
        if not path.exists():raise RuntimeError('BLOCKED BY DATA: cash archive unavailable '+day)
        f=cash_frame(path);f=f[f.series.eq('EQ')&f.stock.isin(seed)].copy()
        assert pd.to_datetime(f.day).dt.strftime('%Y-%m-%d').eq(day).all()
        additions.append(f[columns])
    raw=pd.concat([old,*additions],ignore_index=True);e=raw[raw.stock.isin(seed)&raw.volume.gt(0)&raw.open.gt(0)&raw.close.gt(0)&raw.previous_close.gt(0)].copy()
    e=e.drop_duplicates(['day','stock'],keep=False).sort_values(['day','stock'])
    # Add the unobserved query session as missing prices; every feature below
    # uses completed earlier bars, never the query session's eventual outcome.
    days=pd.Index(sorted(set(e.day)&set(data['official'].index)|{ctx.day}),name='day');names=pd.Index(seed,name='stock')
    a={k:e.pivot(index='day',columns='stock',values=k).reindex(index=days,columns=names) for k in columns[2:]}
    full=np.log(a['close']/a['previous_close']);full=full.where(full.abs().le(np.log(1.35)))
    regular=np.log(a['close']/a['open']).where(full.notna());gap=(full-regular).where(regular.notna())
    m=np.log(data['official'].nifty50.reindex(days)).diff();liquid=a['turnover'].shift().rolling(20,min_periods=10).median();vol=full.shift().rolling(25,min_periods=13).std()
    beta=full.rolling(60,min_periods=35).cov(m).div(m.rolling(60,min_periods=35).var(),axis=0).clip(-1,3).shift();momentum=full.shift().rolling(5,min_periods=4).sum()
    ids=a['isin'].ffill();known=a['close'].notna().cumsum().shift().fillna(0)
    save_local('current-equity-source-receipts.json',dict(decision=ctx.day,receipts=receipts,seed=len(seed),query_outcomes_observed=False))
    return days,names,a,full,regular,gap,liquid,vol,beta,momentum,{},ids,known

def reaction_covariates(e,f,market):
    # Execute the unchanged feature portion of the original event-panel code.
    # Target-dependent row filtering and all predecessor writes are removed.
    tree=ast.parse(inspect.getsource(events.event_panel));fn=tree.body[0];fn.name='feature_only'
    class FeaturesOnly(ast.NodeTransformer):
        def visit_Assign(self,n):
            if any(isinstance(t,ast.Name) and t.id in ['stock_y','tape_y'] for t in n.targets):return None
            return self.generic_visit(n)
        def visit_For(self,n):
            if isinstance(n.target,ast.Name) and n.target.id=='h' and isinstance(n.iter,ast.Name) and n.iter.id=='H':
                return ast.parse("out.append(z | dict(horizon=1))").body[0]
            return self.generic_visit(n)
    fn=FeaturesOnly().visit(fn);body=[]
    for node in fn.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='allrows' for t in node.targets):break
        body.append(node)
    fn.body=body+[ast.parse('return pd.DataFrame(out)').body[0]];tree=ast.fix_missing_locations(tree)
    env=events.__dict__.copy();env['load_market']=lambda:market
    env['csv']=lambda name,*args,**kw:e if name=='issuer-events.csv.gz' else f if name=='primary-fundamental-events.csv.gz' else (_ for _ in ()).throw(KeyError(name))
    exec(compile(tree,'V25-original-reaction-feature-extraction','exec'),env)
    q=env['feature_only']();q=q[q.stage.eq('after_reaction')].copy()
    old=pd.read_csv(root_for(18)/'stock-event-pairs.csv.gz');old=old[old.stage.eq('after_reaction')&old.horizon.eq(1)]
    check=old.merge(q,on=['episode','day','symbol'],suffixes=('_old','_new'),validate='1:1')
    for key in ['reaction_regular','peer_reaction','prior_vol','published_fundamental_surprise','primary_text_sign']:
        np.testing.assert_allclose(check[key+'_old'],check[key+'_new'],atol=2e-12,rtol=0,equal_nan=True)
    # Preserve exactly the historical target-available feature archive; current
    # covariates are allowed without their future unobserved scoring target.
    new=q[q.day.gt(FREEZE)].copy();all_=pd.concat([old,new],ignore_index=True)
    save_local('reaction-feature-replay.json',dict(historical_rows=len(old),matched_rows=len(check),new_covariate_rows=len(new),
        future_target_policy='Feature-only extraction explicitly excludes target generation and target-nonmissing selection. No query-session prices are supplied.',original_code_sha256=sha(ROOT/'research/nifty_forecast_v18/events.py')))
    write_local('current-reaction-covariates.csv.gz',all_)
    return all_

def prepare(ctx,data):
    e,f=corporate_arrivals(ctx);market=stock_market(ctx,data);reaction=reaction_covariates(e,f,market)
    from types import FunctionType
    old_inputs=aggregate.load_inputs();_,_,_,calendar,policy,timing,extra=old_inputs
    facts=pd.read_csv(root_for(18)/'structured-financial-facts.csv.gz',usecols=['source_file','metric','duration']);dur=facts[facts.metric.eq('op_cash')].drop_duplicates('source_file').set_index('source_file').duration
    f=f.copy();f['cash_context_days']=f.source_file.map(dur)
    newdates=[d for d in data['official'].index if FREEZE<d<=ctx.day]
    if ctx.day not in newdates:newdates.append(ctx.day)
    cal=list(data['official'].index)
    newtiming=pd.DataFrame([dict(day=d,origin=cal[cal.index(d)-1] if d in cal else ctx.completed_session,cutoff='preauction_0855',decision=d+'T08:55:00+05:30') for d in newdates])
    timing=pd.concat([timing[timing.cutoff.eq('preauction_0855')],newtiming],ignore_index=True)
    build=FunctionType(aggregate.build.__code__,aggregate.build.__globals__|dict(FREEZE=ctx.day))
    matrix,_=build(e,f,reaction,calendar,policy,timing,extra)
    frozen=pd.read_csv(root_for(18)/'event-aggregate-features.csv.gz');frozen=frozen[frozen.cutoff.eq('preauction_0855')].set_index('day')
    keys=list(aggregate.COUNT+aggregate.FUND+aggregate.REACT+aggregate.DISAG)
    current=matrix.set_index('day')
    np.testing.assert_allclose(current.loc[frozen.index,keys],frozen[keys],atol=2e-10,rtol=0,equal_nan=True)
    write_local('current-corporate-matrix.csv.gz',matrix)
    save_local('current-corporate-replay.json',dict(decision=ctx.day,reference=ctx.completed_session,information_cutoff=ctx.information_cutoff,
        historical_rows=len(frozen),features=keys,source_publication_guard=True,current_row=current.loc[ctx.day,keys].where(current.loc[ctx.day,keys].notna(),None).to_dict(),
        source_snapshot_status='late dry-run; no issue',genuine_issues=0))
    print('Current weekly corporate matrix built after',len(frozen),'historical row replays.',flush=True)
    return current

def prepare_current(ctx,data):
    """Return exact V18/V20 weekly laws and their source/fitted-state receipt."""
    from .native_core import dated_v14,sessions,exact_law_store
    from research.nifty_forecast_v20.native import native_books,magnitude,training_delta
    from research.nifty_forecast_v20.panel import CORPORATE
    from research.nifty_forecast_v20.modeling import timed,matrix
    from research.nifty_forecast_v18.forecast import COUNT,FUND,available,fit_shift
    from research.nifty_forecast_v23.laws import Law
    old_receipt=HOME/'current-corporate-replay.json'
    if old_receipt.exists() and read('pipeline/weekly/current-corporate-replay.json').get('decision')==ctx.day:
        current=pd.read_csv(HOME/'current-corporate-matrix.csv.gz').set_index('day')
    else:current=prepare(ctx,data)
    output=HOME/'preparations'/ctx.day;output.mkdir(parents=True,exist_ok=True)
    # Preserve the exact dated covariate snapshot independently of the latest
    # refresh cache. No original forecast or predecessor artifact is replaced.
    current.to_csv(output/'corporate-matrix.csv.gz')
    h20=root_for(20);p=pd.read_csv(h20/'asof-features.csv.gz');frame=p[p.cutoff.eq('preauction_0855')].set_index('day')
    y=pd.read_csv(h20/'multi-horizon-targets.csv').set_index('day').reindex(frame.index)
    known=y[y.cohort_5.notna()].index
    new=current.index[current.index>frame.index.max()]
    frame=pd.concat([frame,current.loc[new]]).sort_index()
    fields=list(COUNT+FUND);reaction=list(CORPORATE['price_reaction'])
    for column in fields+reaction:frame.loc[current.index,column]=current[column]
    dates=frame.index.to_numpy();calendar=sessions(ctx.day);cash=data['cash'];arc=native_books()
    return_log=np.full(len(frame),np.nan);ends=np.full(len(frame),'9999-12-31',dtype='U10');err=np.full(len(frame),np.nan)
    for d in y.index:
        j=frame.index.get_loc(d);return_log[j]=y.at[d,'return_0_5'];end=y.at[d,'end_0_5']
        if pd.notna(end):ends[j]=end
    for day in known:
        i=frame.index.get_loc(day);a,w=arc[5,day,'V14_exact'];err[i]=return_log[i]-np.log1p(w@a)
    additions=[]
    for day in frame.index[frame.index>known.max()]:
        k=calendar.index(day);target=calendar[k+4]
        if target>ctx.completed_session:continue
        ref=calendar[k-1]
        law,state=dated_v14(ref,5,data);i=frame.index.get_loc(day)
        return_log[i]=np.log(float(cash.at[target,'close'])/float(cash.at[ref,'close']));ends[i]=target;err[i]=return_log[i]-np.log1p(law.moments()[0])
        additions.append(dict(day=day,reference=ref,target=target,actual_return=float(np.expm1(return_log[i])),parent_probability=law.positive(),parent_mean=law.moments()[0],state=state))
    i=frame.index.get_loc(ctx.day);cut=np.array([d for d in dates],dtype='U10')
    x=matrix(frame,fields);xp=matrix(frame,reaction)
    available_all=available(dates,ends,i,return_log,cut)
    delta,fit,tr=fit_shift(x,err,i,available_all,limit=.012)
    past=timed(ends,cut,i,err);t=past[np.isfinite(x[past]).any(axis=1)];omit=t[:-21] if len(t)>21 else t[:0]
    omitted,fit_omit=training_delta(x,err,i,omit,.009)
    tp=past[np.isfinite(xp[past]).any(axis=1)];react,fit_react=training_delta(xp,err,i,tp,.009)
    parent=data['laws'][5];a,w=parent.atoms,parent.weights
    laws={'v18_corporate_native':Law.build((1+a)*np.exp(delta)-1,w),
          'omit_latest_21_training_origins':Law.build(*magnitude(a,w,omitted)),
          'price_reaction':Law.build(*magnitude(a,w,react))}
    states={}
    for name,amount,model,selected,columns in [('v18_corporate_native',delta,fit,tr,fields),('omit_latest_21_training_origins',omitted,fit_omit,omit,fields),('price_reaction',react,fit_react,tp,reaction)]:
        states[name]=dict(training_days=dates[selected].tolist(),last_mature=str(max(ends[selected])) if len(selected) else None,
            shift=float(amount),parameters=model.receipt(columns) if model is not None else None)
        assert not len(selected) or max(ends[selected])<ctx.day
    # Rebuild every newly matured V20 parent at its own dated information
    # cut. These support the next V21 residual fit without freezing its
    # error library at the original265 historical scoring cases.
    matured_price=[];matured_price_laws=[];matured_secondary=[];matured_secondary_laws=[]
    for extra in additions:
        day=extra['day'];j=frame.index.get_loc(day);eligible=timed(ends,cut,j,err)
        trp=eligible[np.isfinite(xp[eligible]).any(axis=1)]
        shifted,model=training_delta(xp,err,j,trp,.009)
        old_parent,parent_state=dated_v14(extra['reference'],5,data)
        aa,ww=magnitude(old_parent.atoms,old_parent.weights,shifted);law=Law.build(aa,ww)
        matured_price.append(dict(day=day,reference=extra['reference'],target_end=extra['target'],actual=extra['actual_return'],mean=law.moments()[0],p=law.positive(),law_index=len(matured_price_laws),
            training_days=dates[trp].tolist(),last_mature=str(max(ends[trp])) if len(trp) else None,shift=float(shifted),parameters=model.receipt(reaction) if model else None))
        matured_price_laws.append(law)
        assert not len(trp) or max(ends[trp])<day
        tc=eligible[np.isfinite(x[eligible]).any(axis=1)];tc=tc[:-21] if len(tc)>21 else tc[:0]
        shifted,m=training_delta(x,err,j,tc,.009);aa,ww=magnitude(old_parent.atoms,old_parent.weights,shifted);law=Law.build(aa,ww)
        matured_secondary.append(dict(day=day,reference=extra['reference'],target_end=extra['target'],actual=extra['actual_return'],mean=law.moments()[0],p=law.positive(),law_index=len(matured_secondary_laws),
            training_days=dates[tc].tolist(),last_mature=str(max(ends[tc])) if len(tc) else None,shift=float(shifted),parameters=m.receipt(fields) if m else None))
        matured_secondary_laws.append(law)
    if matured_price_laws:exact_law_store(output/'newly-matured-price-reaction-laws.npz',matured_price_laws)
    if matured_secondary_laws:exact_law_store(output/'newly-matured-omitted-parent-laws.npz',matured_secondary_laws)
    exact_law_store(output/'weekly-correction-laws.npz',list(laws.values()))
    source_receipts=read('pipeline/weekly/corporate-source-probes.json')['receipts']+read('pipeline/weekly/current-equity-source-receipts.json')['receipts']
    financial_path=HOME/f'sources/{ctx.day}/integrated-complete.json.gz'
    receipt_path=financial_path.with_suffix(financial_path.suffix+'.receipt.json')
    if not receipt_path.exists():receipt_path=financial_path.parent/'integrated-complete.receipt.json'
    financial_receipt=json.loads(receipt_path.read_text())
    source_receipts.append(financial_receipt|dict(file=financial_path.relative_to(ROOT).as_posix(),sha256=sha(financial_path)))
    receipt=dict(generated_at_utc=now(),decision=ctx.__dict__,classification='date-generalized current-data reconstruction; not issued',
        state='VERIFIED',ready_for_later_issue=False,models=[dict(model=name,horizon=5,p=law.positive(),mean=law.moments()[0],variance=law.moments()[1],law_index=j) for j,(name,law) in enumerate(laws.items())],
        newly_matured_training_forecasts=additions,newly_matured_price_reaction_parents=matured_price,newly_matured_omitted_parents=matured_secondary,fit_states=states,source_receipts=source_receipts,
        historical_replay='pipeline/weekly/historical-replay.json',historical_feature_replay='pipeline/weekly/current-corporate-replay.json',
        known_original_quirk='Missing reported earnings periods retain the original pandas-NaN deduplication behavior;430 historical duplicates depend on it. Changing it would be a new model.',
        allowed_corporate_features=fields+reaction,excluded_stale_controls='The inherited EXTRA delivery/participant/bulk fields in the general aggregate cache are not refreshed here and are NEVER included in these corporate correction designs.',
        remaining={'anchor_asymmetry':'BLOCKED BY REPLAY: current V21 stock/sector forecast-proxy matrix has not passed exact reconstruction; historical265-law proxy generation is verified.',
            'V22_weekly':'BLOCKED BY REPLAY: current V21/proxy-dependent domestic and international transfer feature rows are unverified.',
            'V23_weekly':'BLOCKED BY REPLAY: current exact V22 parent and17-input worst-environment row are unverified.'},new_issues=0)
    (output/'receipt.json').write_text(json.dumps(receipt,indent=2,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v)),encoding='utf-8')
    save_local('current-generation-status.json',receipt)
    print('Current weekly V18/V20 correction laws generated:',[(n,round(v.positive(),6)) for n,v in laws.items()],flush=True)
    return laws,receipt

def main():
    import argparse
    from .native_core import Decision,prepare as core_prepare
    parser=argparse.ArgumentParser();parser.add_argument('--decision-date',required=True);parser.add_argument('--completed-session');parser.add_argument('--refresh-features',action='store_true');args=parser.parse_args()
    ctx=Decision.make(args.decision_date,5,completed_session=args.completed_session);data=core_prepare(ctx)
    if args.refresh_features:prepare(ctx,data)
    prepare_current(ctx,data)

if __name__=='__main__':main()
