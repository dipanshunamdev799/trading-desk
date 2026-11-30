"""Date-generalized, read-only native preparation and exact V14 cores.

No predecessor generator is invoked. Pure predecessor mathematics is reused,
while every newly acquired observation and preparation is written only in V25.
"""
import argparse,io,time,joblib
from dataclasses import dataclass
from urllib.parse import quote
from zipfile import ZipFile
from concurrent.futures import ThreadPoolExecutor
import requests
from scipy.linalg import solve
from .common import *
from research.nifty_forecast_v24.forward import credential
from research.nifty_forecast_v24.native_current import native_features,phase_laws,grid
from research.nifty_forecast_v24.pipeline import native_v14
from research.nifty_forecast_v24.laws import Law
from research.nifty_forecast_v12.alignment import HOLIDAYS,AMENDMENTS,ANNUAL,term_iv
from research.nifty_forecast_v12.phase import basis
from research.nifty_forecast_v14.volatility import filter_garch,forecast_variance,fit_garch,PROC_SPEC,MINV,MAXV
from research.nifty_forecast_v12.options import expiry_surface,Method

V5=root_for(5);V6=root_for(6);V8=root_for(8);V10=root_for(10);V11=root_for(11);V12=root_for(12);V13=root_for(13);V14=root_for(14)

class PipelineFailure(RuntimeError):
    def __init__(self,state,reason):super().__init__(reason);self.state=state

def sessions(asof):
    """As-announced exchange calendar, bounded to the authorized observation years."""
    holidays={f'{y}-{d}' for y,items in HOLIDAYS.items() if y==2025 or asof>='2025-12-12' for d in items.split()}
    added={'2026-11-08'} if asof>='2025-12-12' else set()
    for published,day,opened,_ in AMENDMENTS:
        if published<=asof:
            if opened:added.add(day)
            else:holidays.add(day)
    return [d.strftime('%Y-%m-%d') for d in pd.date_range(FIRST,LAST) if d.strftime('%Y-%m-%d') in added or (d.weekday()<5 and d.strftime('%Y-%m-%d') not in holidays)]

@dataclass(frozen=True)
class Decision:
    day:str
    timestamp:str
    information_cutoff:str
    completed_session:str
    horizon:int
    @classmethod
    def make(cls,day,horizon=21,timestamp=None,information_cutoff=None,completed_session=None):
        if not FIRST<=day<=LAST or horizon not in (5,21):raise PipelineFailure('BLOCKED BY CALENDAR','Decision/horizon outside authorized2025–2026 scope')
        cut=pd.Timestamp(timestamp or day+'T09:10:00+05:30')
        info=pd.Timestamp(information_cutoff or day+'T08:55:00+05:30')
        if cut.tzinfo is None or info.tzinfo is None:raise PipelineFailure('BLOCKED BY CALENDAR','Timezone-aware timestamps required')
        cut=cut.tz_convert('Asia/Kolkata');info=info.tz_convert('Asia/Kolkata')
        if cut.date().isoformat()!=day or (cut.hour,cut.minute,cut.second,cut.microsecond)!=(9,10,0,0) or info!=cut-pd.Timedelta(minutes=15):
            raise PipelineFailure('BLOCKED BY CALENDAR','Native09:10 and exact08:55 snapshot required')
        cal=sessions(day)
        if day not in cal:raise PipelineFailure('BLOCKED BY CALENDAR','Decision is not an announced exchange session')
        i=cal.index(day)
        if i==0 or i+horizon>len(cal):raise PipelineFailure('BLOCKED BY CALENDAR','Reference unavailable or target would extend into2027')
        previous=cal[i-1]
        if completed_session is not None and completed_session!=previous:raise PipelineFailure('BLOCKED BY CALENDAR','Completed-session date is stale or inconsistent with decision calendar')
        return cls(day,cut.isoformat(),info.isoformat(),previous,horizon)
    @property
    def targets(self):
        cal=sessions(self.day);i=cal.index(self.day);return cal[i:i+self.horizon]
    @property
    def folded_reference(self):
        cal=sessions(self.day);first=next(d for d in cal if d[:7]==self.day[:7]);return cal[cal.index(first)-1]
    @property
    def new_sessions(self):return [d for d in sessions(self.day) if FREEZE<d<=self.completed_session]

def exact_law_store(path,laws):
    path.parent.mkdir(parents=True,exist_ok=True);size=np.array([len(v.atoms) for v in laws],np.int64)
    np.savez_compressed(path,atoms=np.concatenate([v.atoms for v in laws]),weights=np.concatenate([v.weights for v in laws]),offsets=np.r_[0,size.cumsum()])

def emit(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else str(x)),encoding='utf-8')

def get_bytes(url,path,auth=None):
    """GET-only capture; secret header is never serialized or included in errors."""
    receipt_path=path.with_suffix(path.suffix+'.receipt.json')
    if path.is_file() and receipt_path.is_file():
        receipt=json.loads(receipt_path.read_text());assert sha(path)==receipt['sha256'];return path.read_bytes(),receipt
    rec=dict(url=url,sent_at_utc=now());headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
    if auth:headers['Authorization']='Bearer '+auth
    try:
        r=requests.get(url,headers=headers,timeout=(7,20));rec.update(status=r.status_code,received_at_utc=now(),server_date=r.headers.get('Date'))
        if not r.ok:return None,rec
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(r.content)
        rec.update(file=str(path.relative_to(ROOT)),sha256=sha(path));emit(receipt_path,rec)
        return r.content,rec
    except requests.RequestException as e:return None,rec|dict(error=type(e).__name__)

def daily_extensions(ctx,names):
    identities=read('requested-universe.json',V5)['identities'];records=[];result={};auth=credential()
    if not auth:raise PipelineFailure('BLOCKED BY DATA','Read-only analytics credential unavailable')
    def one(name):
        # Existing source receipt is retained verbatim, including its actual late
        # acquisition time; it never becomes a historical pre-cutoff receipt.
        old=V24/f'pipeline/domestic-extensions/{name}.json'
        if FREEZE<ctx.completed_session<='2026-11-25' and old.is_file():
            doc=json.loads(old.read_text());return name,doc['candles'],dict(reused_file=str(old.relative_to(ROOT)),reused_sha256=sha(old),**doc['receipt'])
        url='https://api.upstox.com/v3/historical-candle/'+quote(identities[name]['key'],safe='')+'/days/1/'+ctx.completed_session+'/2026-11-18'
        raw,rec=get_bytes(url,OUT/f'pipeline/sources/daily/{name}-{ctx.completed_session}.json',auth)
        time.sleep(.5)
        return name,[] if raw is None else json.loads(raw).get('data',{}).get('candles',[]),rec
    with ThreadPoolExecutor(max_workers=2) as pool:received=list(pool.map(one,names))
    for name,candles,rec in received:
        records.append(dict(instrument=name,**rec))
        if not candles:raise PipelineFailure('BLOCKED BY DATA','Missing daily extension: '+name)
        f=pd.DataFrame(candles,columns=['ts','open','high','low','close','volume','oi'])
        f['day']=pd.to_datetime(f.ts,utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%Y-%m-%d')
        f=f[f.day.isin(ctx.new_sessions)].set_index('day').sort_index()
        if f.index.has_duplicates or f.index.tolist()!=ctx.new_sessions:raise PipelineFailure('BLOCKED BY DATA','Incomplete completed-session extension: '+name)
        a=f[['open','high','low','close']].to_numpy(float)
        if not np.isfinite(a).all() or (a<=0).any() or (a[:,1]<a.max(axis=1)).any() or (a[:,2]>a.min(axis=1)).any():raise PipelineFailure('BLOCKED BY DATA','Invalid OHLC: '+name)
        result[name]=f
    return result,records

def official_extensions(ctx):
    records=[];rows=[]
    for day in ctx.new_sessions:
        old=V24/f'pipeline/official-index-extensions/{day}.csv'
        if old.is_file():
            payload=old.read_bytes();rp=old.with_suffix('.receipt.json');rec=json.loads(rp.read_text()) if rp.exists() else {}
            rec=rec|dict(file=str(old.relative_to(ROOT)),sha256=sha(old),reused=True)
        else:
            url=f'https://nsearchives.nseindia.com/content/indices/ind_close_all_{pd.Timestamp(day):%d%m%Y}.csv'
            payload,rec=get_bytes(url,OUT/f'pipeline/sources/official/{day}.csv')
        records.append(rec)
        if payload is None:raise PipelineFailure('BLOCKED BY DATA','Missing official index archive '+day)
        f=pd.read_csv(io.BytesIO(payload),skipinitialspace=True)
        if not pd.to_datetime(f['Index Date'],dayfirst=True).dt.strftime('%Y-%m-%d').eq(day).all():raise PipelineFailure('BLOCKED BY DATA','Official archive date mismatch')
        k=f['Index Name'].str.strip().str.lower().str.replace(r'[^a-z0-9]','',regex=True)
        if k.duplicated().any():raise PipelineFailure('BLOCKED BY DATA','Duplicate official index identity')
        rows.append(pd.Series(pd.to_numeric(f['Closing Index Value'],errors='coerce').to_numpy(),index=k,name=day))
    return pd.DataFrame(rows).sort_index(),records

def options(ctx):
    frames=[];receipts=[]
    for day in ctx.new_sessions:
        old=V23/f'forward/native-inputs/NIFTY-FO-{day}.csv.gz'
        if old.is_file():
            f=pd.read_csv(old);rec=dict(file=str(old.relative_to(ROOT)),sha256=sha(old),reused=True,
                received_at_utc=next(x['received_at'] for x in read('forward/native-source-readiness.json',V23)['authenticated_options'] if x['day']==day))
        else:
            url=f'https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{day.replace("-","")}_F_0000.csv.zip'
            payload,rec=get_bytes(url,OUT/f'pipeline/sources/fo/{day}.zip')
            if payload is None:raise PipelineFailure('BLOCKED BY DATA','Missing official derivatives archive '+day)
            with ZipFile(io.BytesIO(payload)) as z:
                if len(z.namelist())!=1:raise PipelineFailure('BLOCKED BY DATA','Unexpected derivatives archive layout')
                with z.open(z.namelist()[0]) as stream:f=pd.read_csv(stream,low_memory=False)
            f=f[f.TckrSymb.eq('NIFTY')].copy()
        receipts.append(dict(observation_day=day,**rec))
        f=f.rename(columns={'TradDt':'day','FinInstrmTp':'kind','FininstrmActlXpryDt':'expiry','StrkPric':'strike','OptnTp':'side','ClsPric':'close','SttlmPric':'settlement','TtlTradgVol':'volume','OpnIntrst':'oi'})
        f['day']=pd.to_datetime(f.day,format='mixed').dt.strftime('%Y-%m-%d');f['expiry']=pd.to_datetime(f.expiry,format='mixed').dt.strftime('%Y-%m-%d')
        if not f.day.eq(day).all():raise PipelineFailure('BLOCKED BY DATA','Derivatives archive date mismatch')
        frames.append(f)
    return pd.concat(frames,ignore_index=True),receipts

def sector_sync(ctx):
    increments={};receipts=[];auth=credential()
    for name,label in [('bank','Nifty Bank'),('financial','Nifty Fin Service'),('it','Nifty IT'),('auto','Nifty Auto')]:
        old=V24/f'pipeline/intraday-extensions/{name}.json'
        if FREEZE<ctx.completed_session<='2026-11-25' and old.is_file():
            doc=json.loads(old.read_text());body,rec=doc['body'],doc['receipt']
            rec=rec|dict(reused_file=str(old.relative_to(ROOT)),reused_sha256=sha(old))
        else:
            url='https://api.upstox.com/v3/historical-candle/'+quote('NSE_INDEX|'+label,safe='')+'/minutes/25/'+ctx.completed_session+'/2026-11-18'
            payload,rec=get_bytes(url,OUT/f'pipeline/sources/intraday/{name}-{ctx.completed_session}.json',auth)
            body=None if payload is None else json.loads(payload)
        receipts.append(dict(instrument=name,**rec))
        if not body:raise PipelineFailure('BLOCKED BY DATA','Missing complete sector intraday history '+name)
        f=pd.DataFrame(body['data']['candles'],columns=['ts','open','high','low','close','volume','oi'])
        dt=pd.to_datetime(f.ts,utc=True).dt.tz_convert('Asia/Kolkata');f['day']=dt.dt.strftime('%Y-%m-%d');f['minute']=dt.dt.hour*60+dt.dt.minute
        for day,g in f[f.day.isin(ctx.new_sessions)].groupby('day'):
            g=g.sort_values('minute');a=g[['open','high','low','close']].to_numpy(float)
            if not np.array_equal(g.minute,np.arange(555,930,25)) or not np.isfinite(a).all() or (a<=0).any():raise PipelineFailure('BLOCKED BY DATA','Invalid sector intraday grid')
            if (a[:,1]<a.max(axis=1)).any() or (a[:,2]>a.min(axis=1)).any():raise PipelineFailure('BLOCKED BY DATA','Invalid sector intraday OHLC')
            increments.setdefault(day,{})[name]=np.diff(np.log(np.r_[a[0,0],a[:,3]]))
    if set(increments)!=set(ctx.new_sessions) or any(len(v)!=4 for v in increments.values()):raise PipelineFailure('BLOCKED BY DATA','Incomplete synchronized sector histories')
    result={day:float(np.corrcoef(np.column_stack([v[k] for k in ['bank','financial','it','auto']]).T)[np.triu_indices(4,1)].mean()) for day,v in increments.items()}
    return pd.Series(result),receipts

def dated_surface(fo,cash):
    rows=[]
    for (day,expiry),g in fo[fo.kind.eq('IDO')].groupby(['day','expiry']):
        if not 2<=(pd.Timestamp(expiry)-pd.Timestamp(day)).days<=72:continue
        fut=fo[fo.day.eq(day)&fo.kind.eq('IDF')&fo.expiry.eq(expiry)&fo.volume.gt(0)].sort_values('volume').tail(1)
        q,_,_=expiry_surface(g,float(cash.at[day,'close']),float(fut.close.iloc[0]) if len(fut) else np.nan,Method('TRADE'));rows.append(q)
    return pd.DataFrame(rows)

def align_one(day,h,official,surface,ctx):
    prev=official.index[official.index.get_loc(day)-1]
    g=surface[surface.day.eq(prev)&surface.iv_status.eq('accepted')].sort_values('dte');alive=g[g.expiry.gt(day)]
    targets=[d for d in sessions(ctx.day) if d>day]
    if len(targets)<h or alive.empty:raise PipelineFailure('BLOCKED BY CALENDAR','Missing authorized maturity or source surface')
    target=targets[h-1];dte=(pd.Timestamp(target)-pd.Timestamp(prev)).days
    selected=alive.iloc[int(np.argmin(abs(alive.dte.to_numpy()-dte)))]
    bracket,*_=term_iv(alive,dte,allow_nearest=False)
    iv7,*_=term_iv(g,7,allow_nearest=False);iv30,*_=term_iv(g,30,allow_nearest=False)
    return dict(option_source_day=prev,planned_target=target,atm=float(selected.atm_iv) if h==5 else bracket,
        iv_nearest=float(selected.atm_iv),iv_bracket=bracket,iv_skew=float(selected.skew_down_minus_up),term_slope=iv30-iv7)

def labels(cash,index,h):
    p=cash.close.reindex(index)
    return pd.DataFrame({'return':p.shift(-h)/p-1,'endpoint_return':p.shift(-h)/p-1,'endpoint':pd.Series(index,index=index).shift(-h)},index=index)

def phase_prepare(x,y,anchor,pos):
    pool=y.index[y.endpoint.notna()&y.endpoint.lt(anchor)&y['return'].notna()]
    if len(pool)<85:raise PipelineFailure('BLOCKED BY DATA','Insufficient matured phase history')
    valid=pool[-28:];inner=pool[y.loc[pool,'endpoint'].lt(valid[0])]
    if len(inner)<38:raise PipelineFailure('BLOCKED BY DATA','Insufficient purged inner phase history')
    def one(dates,query):
        a,b,reg,scale,transform=basis(x.loc[dates],y.loc[dates,'return'].to_numpy(),query,pos,5)
        observed=pos.loc[dates].to_numpy();response=y.loc[dates,'return'].to_numpy();phases={}
        for k in range(5):
            use=observed%5==k;n=int(use.sum())
            if n>=3:
                beta=solve(a[use].T@a[use]+125*n/len(a)*reg,a[use].T@response[use],assume_a='pos',check_finite=False)
                phases[k]=dict(beta=beta,prediction=b@beta,rows=n)
        return dict(scale=scale,basis=transform,phases=phases)
    large=one(pool,x.tail(1));small=one(inner,x.loc[valid])
    return dict(outer=large,inner=small,training=pool.tolist(),validation=valid.tolist(),inner_dates=inner.tolist(),pool=pool[-252:].tolist(),fold_anchor=anchor)

def core_inputs(ctx):
    complete_at=pd.Timestamp(ctx.completed_session+'T16:30:00+05:30').tz_convert('UTC')
    if pd.Timestamp.now(tz='UTC')<complete_at:
        raise PipelineFailure('BLOCKED BY DATA','Required completed cash session has not passed its16:30 observation guard')
    from research.nifty_forecast_v5.data import load
    raw,_=load();frozen=pd.read_csv(V8/'native.csv',index_col=0)
    names=['nifty_spot','india_vix']+[k for k in raw if any(c.startswith('i_'+k+'_rel') for c in frozen)]
    raw={k:raw[k].loc[:FREEZE].copy() for k in names}
    baseline=native_features(raw,list(frozen),frozen.index[0]);np.testing.assert_allclose(baseline.reindex(frozen.index),frozen,atol=2e-12,rtol=0,equal_nan=True)
    ext,receipts=daily_extensions(ctx,names)
    for name in names:raw[name]=pd.concat([raw[name],ext[name]])
    cash=raw['nifty_spot'];native=native_features(raw,list(frozen),frozen.index[0])
    fresh,rec=official_extensions(ctx);receipts+=rec
    official=pd.concat([pd.read_csv(V11/'official-index-closes.csv',index_col=0),fresh])
    np.testing.assert_allclose(cash.loc[ctx.new_sessions,'close'],official.loc[ctx.new_sessions,'nifty50'],atol=.05,rtol=0)
    fo,rec=options(ctx);receipts+=rec
    surface=pd.concat([pd.read_csv(V12/'surface-quality.csv',low_memory=False).query("method=='TRADE'"),dated_surface(fo,cash)],ignore_index=True)
    sync,rec=sector_sync(ctx);receipts+=rec
    return dict(raw=raw,cash=cash,native=native,official=official,surface=surface,fo=fo,new_sync=sync,receipts=receipts)

def monthly_features(ctx,data):
    raw,cash,native,official=data['raw'],data['cash'],data['native'],data['official']
    c=raw['nifty_spot'].close;market=c.pct_change(5,fill_method=None)
    r=pd.DataFrame({k:raw[k].close.reindex(c.index).pct_change(5,fill_method=None) for k in ['bank_nifty','nifty_financial','nifty_fmcg','nifty_pharma','nifty_auto','nifty_metal','nifty_energy']})
    bank=r.bank_nifty-r.nifty_financial
    beta=bank.rolling(63,min_periods=31).cov(market)/market.rolling(63,min_periods=31).var().clip(lower=1e-8)
    finance=(bank-beta.shift()*market).diff(5)
    defensive=r[['nifty_fmcg','nifty_pharma']].mean(axis=1)-r[['nifty_auto','nifty_metal','nifty_energy']].mean(axis=1)
    beta=defensive.rolling(63,min_periods=35).cov(market)/market.rolling(63,min_periods=35).var().clip(lower=1e-8)
    defensive=(defensive-beta.shift()*market).diff(5)
    lp=np.log(official);spread=lp.nifty500equalweight-lp.nifty500
    sectors=['niftybank','niftyfinancialservices','niftyauto','niftyit','niftyfmcg','niftypharma','niftymetal','niftyenergy']
    mom=lp[sectors].diff(5).abs();shares=mom.div(mom.sum(axis=1).replace(0,np.nan),axis=0)
    d=pd.DataFrame(index=cash.index);d['finance']=finance;d['defensive']=defensive
    d['breadth5']=spread.diff(5).shift();d['breadth21']=spread.diff(21).shift();d['concentration']=(shares**2).sum(axis=1,min_count=1).shift();d['sector_dispersion']=native.i_dispersion
    logs=np.log(cash.close);d['rv21']=np.log(official.nifty50).diff().rolling(21,min_periods=15).std()*np.sqrt(252)
    d['trend5']=logs.diff(5);d['trend_acceleration']=logs.diff(5)-logs.diff(5).shift(5)
    process=pd.read_csv(V14/'daily-process-features.csv',index_col=0)
    allclose=pd.concat([process.path_close.loc[:FREEZE],cash.loc[ctx.new_sessions,'close']])
    from research.nifty_forecast_v14.data import streaks
    d['sign_streak']=pd.Series(streaks(allclose.to_numpy()),index=allclose.index)
    d['sector_sync']=pd.concat([pd.read_csv(V10/'sector-intraday.csv').set_index('day').intra_sync,data['new_sync']]).reindex(d.index)
    d['f_resid_change']=d.finance.diff(5);d['breadth_change']=d.breadth5.diff(5)
    historical=pd.read_csv(V14/'features-21.csv',index_col=0)
    fields=['finance','defensive','breadth5','breadth21','concentration','sector_dispersion','trend5','trend_acceleration','sign_streak','sector_sync','f_resid_change','breadth_change','rv21']
    common=historical.index[historical.index>='2025-09-01']
    np.testing.assert_allclose(d.loc[common,fields],historical.loc[common,fields],atol=2e-10,rtol=0,equal_nan=True)
    new=d.loc[ctx.new_sessions].copy()
    for day in ctx.new_sessions:
        for key,val in align_one(day,21,official,data['surface'],ctx).items():new.loc[day,key]=val
    x=pd.concat([historical,new]);x['atm1']=x.atm.diff();x['vrp']=x.atm**2-x.rv21**2
    x['rotation_risk']=x.finance*x.vrp;x['breadth_expansion']=x.breadth5*x.atm1;x['breadth_iv']=x.breadth21*x.atm
    return x,dict(historical_rows=len(common),fields=fields)

def gjr_prepare(ctx,data):
    process=pd.read_csv(V14/'daily-process-features.csv',index_col=0)
    close=pd.concat([process.path_close.loc[:FREEZE],data['cash'].loc[ctx.new_sessions,'close']])
    r=np.log(close).diff().fillna(0)*100
    fits=[f for f in read('process-fits.json',V14) if f['method']=='gjr_student' and f['origin'][:7]==ctx.completed_session[:7] and f['fit_last']<=ctx.completed_session]
    if fits:
        old=fits[0];start=old['fit_first'];p=old['parameters'].copy();fit_last=old['fit_last'];origin=old['origin']
    else:
        month=ctx.completed_session[:7];first=next(d for d in close.index if d[:7]==month)
        i=close.index.get_loc(first);lo=max(1,i-300+1);start=close.index[lo];fit_last=first;origin=first
        a=r.loc[start:first].to_numpy();p=fit_garch(a,np.zeros(len(a)),PROC_SPEC['gjr_student'])
    values=r.loc[start:ctx.completed_session].to_numpy()
    p['next_variance']=float(np.clip(filter_garch(values,np.zeros(len(values)),p,p['initial'])[-1],MINV,MAXV))
    curve=forecast_variance(p,np.zeros(21));annual=float(np.sqrt(np.mean(curve)*252)/100)
    return annual,dict(fit_first=start,fit_last=fit_last,fit_origin=origin,filtered_through=ctx.completed_session,parameters=p,variance_curve=curve,annualized_rms=annual)

def prepare(ctx):
    data=core_inputs(ctx);base_index=pd.read_csv(V6/'price.csv',index_col=0).index
    index=base_index.append(pd.Index(ctx.new_sessions));cash=data['cash'];native=data['native'].reindex(index)
    yy={h:labels(cash,index,h) for h in (5,21)}
    position=pd.Series(np.arange(len(index)),index=index)
    phase=phase_prepare(native,yy[5],ctx.folded_reference,position)
    phase_law=phase_laws(phase,native.loc[[ctx.completed_session]],yy[5])[0]
    results={};notes={};neutral=[]
    for h in (5,21):
        y=yy[h];pool=y.index[y.endpoint.notna()&y.endpoint.lt(ctx.folded_reference)&y['return'].notna()][-252:]
        hist=y.loc[pool,'return'].to_numpy();neutral.append(Law.build(np.r_[-np.maximum(abs(hist),1e-9),np.maximum(abs(hist),1e-9)]))
        notes['neutral_'+str(h)]=dict(training=pool.tolist(),latest_mature=y.loc[pool,'endpoint'].max(),fold_anchor=ctx.folded_reference)
    x,feature_replay=monthly_features(ctx,data);annual,gjr=gjr_prepare(ctx,data)
    for h,prior in [(5,phase_law),(21,neutral[1])]:
        a,mu,sd=grid(prior);atm=align_one(ctx.completed_session,h,data['official'],data['surface'],ctx)['atm']
        if not np.isfinite(atm):raise PipelineFailure('BLOCKED BY DATA','Unbracketed native ATM risk input')
        y=yy[h];tr=y.index[y.endpoint.notna()&y.endpoint.lt(ctx.completed_session)][-178:]
        law,note=native_v14(h,a,mu,sd,atm,annual,x.loc[[ctx.completed_session]],x.loc[tr],y.loc[tr])
        results[h]=law;notes['v14_'+str(h)]=note|dict(training=tr.tolist(),last_mature=y.loc[tr,'endpoint'].max(),atm=atm)
    data.update(laws=results,neutral=neutral,phase=phase,phase_law=phase_law,monthly_features=x,labels=yy,notes=notes,gjr=gjr,feature_replay=feature_replay)
    return data

def frozen_v14(reference_day,h):
    """Causally reconstruct an unscored pre-freeze origin without future fits."""
    if not FIRST<=reference_day<=FREEZE:raise PipelineFailure('BLOCKED BY REPLAY','Frozen helper is restricted to the original vintage')
    y=pd.read_csv(V14/f'targets-{h}.csv',index_col=0);x=pd.read_csv(V14/f'features-{h}.csv',index_col=0)
    x['rotation_risk']=x.finance*x.vrp;x['breadth_expansion']=x.breadth5*x.atm1;x['breadth_iv']=x.breadth21*x.atm
    if h==21:
        nextday=next(d for d in sessions(reference_day) if d>reference_day);ctx=Decision.make(nextday,h)
        labels_=pd.read_csv(V6/f'labels-{h}.csv',index_col=0)
        pool=labels_.index[labels_.endpoint.notna()&labels_.endpoint.lt(ctx.folded_reference)&labels_['return'].notna()][-252:]
        hist=labels_.loc[pool,'return'].to_numpy(float)
        prior=Law.build(np.r_[-np.maximum(abs(hist),1e-9),np.maximum(abs(hist),1e-9)])
    else:
        nextday=next(d for d in sessions(reference_day) if d>reference_day);ctx=Decision.make(nextday,h)
        native=pd.read_csv(V8/'native.csv',index_col=0);labels_=pd.read_csv(V6/'labels-5.csv',index_col=0)
        pos=pd.Series(np.arange(len(native)),index=native.index)
        state=phase_prepare(native,labels_,ctx.folded_reference,pos)
        prior=phase_laws(state,native.loc[[reference_day]],labels_)[0]
    if h==21:
        process=read('process-states.json',V14)[reference_day]['gjr_student']
        annual=float(np.sqrt(np.mean(process['variance_curve'][:h])*252)/100)
    else:annual=0.  # Weekly native formula uses ATM IV; no GJR dependency.
    tr=y.index[y.endpoint.notna()&y.endpoint.lt(reference_day)][-178:]
    a,mu,sd=grid(prior)
    return native_v14(h,a,mu,sd,float(x.at[reference_day,'atm']),annual,x.loc[[reference_day]],x.loc[tr],y.loc[tr])

def dated_v14(reference_day,h,data):
    """Recover a past completed-close parent using its own fit/cut, not today's."""
    if reference_day<=FREEZE:return frozen_v14(reference_day,h)
    decision=next(d for d in sessions(reference_day) if d>reference_day);ctx=Decision.make(decision,h)
    if reference_day>data['cash'].index[-1]:raise PipelineFailure('BLOCKED BY DATA','Past parent requires an unavailable completed close')
    if h!=5:raise PipelineFailure('BLOCKED BY REPLAY','Post-freeze monthly historical parents need separately dated GJR/178-origin preparation')
    native=data['native'].loc[:reference_day];index=native.index;y=labels(data['cash'],index,5);pos=pd.Series(np.arange(len(index)),index=index)
    state=phase_prepare(native,y,ctx.folded_reference,pos);prior=phase_laws(state,native.loc[[reference_day]],y)[0]
    a,mu,sd=grid(prior);atm=align_one(reference_day,5,data['official'],data['surface'],ctx)['atm']
    law,note=native_v14(5,a,mu,sd,atm,0.)
    return law,note|dict(fold_anchor=ctx.folded_reference,latest_training_target=y.loc[state['training'],'endpoint'].max(),classification='dated causal reconstruction, never genuine old issue')

def save_preparation(ctx,data,tag='current'):
    home=OUT/f'pipeline/preparations/{ctx.day}/{tag}';home.mkdir(parents=True,exist_ok=True)
    exact_law_store(home/'v14-laws.npz',[data['laws'][h] for h in (5,21)])
    exact_law_store(home/'neutral-laws.npz',data['neutral']);exact_law_store(home/'phase-law.npz',[data['phase_law']])
    data['native'].to_csv(home/'native-features.csv');data['monthly_features'].to_csv(home/'monthly-features.csv')
    data['cash'].to_csv(home/'cash.csv');data['official'].to_csv(home/'official-indices.csv');data['surface'].to_csv(home/'option-surfaces.csv',index=False)
    joblib.dump(data['phase'],home/'phase-prepared-state.joblib',compress=3)
    receipt=dict(generated_at_utc=now(),classification='current-data reconstruction; not a genuine issue',decision=ctx.__dict__,targets=ctx.targets,
        feature_replay=data['feature_replay'],fitted_states=data['notes'],gjr=data['gjr'],source_receipts=data['receipts'],
        laws=[dict(horizon=h,p=data['laws'][h].positive(),mean=data['laws'][h].moments()[0],variance=data['laws'][h].moments()[1]) for h in (5,21)],new_issues=0)
    emit(home/'receipt.json',receipt);return home

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--decision-date',required=True);parser.add_argument('--completed-session');parser.add_argument('--decision-timestamp');parser.add_argument('--information-cutoff');parser.add_argument('--horizon',type=int,default=21);parser.add_argument('--tag',default='current');args=parser.parse_args()
    try:
        ctx=Decision.make(args.decision_date,args.horizon,args.decision_timestamp,args.information_cutoff,args.completed_session)
        data=prepare(ctx);home=save_preparation(ctx,data,args.tag)
        print('Prepared exact native V14 cores',ctx.day,'completed',ctx.completed_session,'at',home,flush=True)
    except PipelineFailure as e:
        save('pipeline/latest-core-failure.json',dict(checked_at_utc=now(),state=e.state,reason=str(e),request=vars(args),new_issues=0));raise

if __name__=='__main__':main()
