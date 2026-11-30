"""Append authoritative post18:00 settlements without amending original issues."""
import io,json,hashlib
from urllib.parse import quote
import numpy as np
import pandas as pd
from .forecast_bootstrap import ROOT,RUN,OPS,sha,emit,now
from .forecast_engine.native_core import get_bytes,credential,PipelineFailure,sessions,root_for
from research.nifty_forecast_v4.distributions import Distribution
from research.nifty_forecast_v24.laws import Law,score

def outcome(day,reference,target_sessions):
    at=pd.Timestamp.now(tz='Asia/Kolkata')
    if at<pd.Timestamp(day+'T18:00:00+05:30'):raise PipelineFailure('BLOCKED BY DATA','Originaltarget18:00ISToutcomeguardnotpassed')
    expected=[d for d in sessions(day) if reference<d<=day]
    if expected!=target_sessions:raise PipelineFailure('BLOCKED BY CALENDAR','Originaltargetsequenceconflictswithannouncedcalendar')
    token=credential()
    if not token:raise PipelineFailure('BLOCKED BY DATA','Read-onlyauthenticatedoutcomecredentialunavailable')
    url='https://api.upstox.com/v3/historical-candle/'+quote('NSE_INDEX|Nifty 50',safe='')+'/days/1/'+day+'/'+reference
    home=OPS/f'settlement-sources/{day}';home.mkdir(parents=True,exist_ok=True)
    raw,receipt=get_bytes(url,home/'authenticated-daily.json',token)
    if raw is None:raise PipelineFailure('BLOCKED BY DATA','Authenticatedcompletedcashcandlesunavailable')
    bars={}
    for c in json.loads(raw)['data']['candles']:
        d=pd.Timestamp(c[0]).tz_convert('Asia/Kolkata').date().isoformat();bars[d]=np.asarray(c[1:5],float)
    receipts=[receipt];official={}
    for d in [reference,*target_sessions]:
        payload,rec=get_bytes(f'https://nsearchives.nseindia.com/content/indices/ind_close_all_{pd.Timestamp(d):%d%m%Y}.csv',home/(d+'.csv'));receipts.append(rec)
        if payload is None or d not in bars:raise PipelineFailure('BLOCKED BY DATA','Missingofficial/authenticatedcompletedcashsession'+d)
        f=pd.read_csv(io.BytesIO(payload),skipinitialspace=True);key=f['Index Name'].str.lower().str.replace(r'[^a-z0-9]','',regex=True);row=f[key.eq('nifty50')]
        if len(row)!=1 or pd.to_datetime(row['Index Date'],dayfirst=True).dt.strftime('%Y-%m-%d').iloc[0]!=d:raise PipelineFailure('BLOCKED BY DATA','Officialcasharchiveidentity/datefailure')
        columns=['Open Index Value','High Index Value','Low Index Value','Closing Index Value'];marks=row[columns].iloc[0].to_numpy(float)
        if not np.isfinite(marks).all() or np.min(marks)<=0 or np.max(abs(marks-bars[d]))>.05:raise PipelineFailure('BLOCKED BY DATA','Official/authenticatedcashOHLCmismatch'+d)
        official[d]=marks
    emit(home/'verified.json',dict(state='VERIFIED',checked_at_utc=now(),day=day,reference=reference,target_sessions=target_sessions,official_ohlc={d:x.tolist() for d,x in official.items()},receipts=receipts))
    return official,home/'verified.json'

def exclusive(path,payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as f:json.dump(payload,f,indent=2,allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else str(x))

def legacy_laws(row):
    """Decode the authentic issued schemas; never replace a missing law."""
    version=row.get('version');name=row.get('model') or row.get('name') or row.get('key');result={};sources=[]
    if version=='V4':
        from research.nifty_forecast_v4.ledger import events,verify_files
        path=root_for(4)/'prospective-ledger.jsonl';event=next(x for x in events(path) if x['kind']=='FORECAST' and x['hash']==row['issue_hash']);verify_files(event)
        frozen=event['payload']['forecasts'][str(row['horizon'])];assert frozen['target_sessions']==row['target_sessions']
        result={k:('terminal',Law.build(np.array(v['atoms']),np.array(v['weights']))) for k,v in frozen['distributions'].items()};sources=[dict(file=path.relative_to(ROOT).as_posix(),sha256=sha(path))]
        return result,sources
    base=root_for(int(version[1:])) if version else root_for(23);path=base/(row.get('file') or row.get('law') or row.get('law_file'))
    expected=row.get('sha256') or row.get('law_sha256')
    if not expected or sha(path)!=expected:raise PipelineFailure('BLOCKED BY REPLAY','Originallegacyissuedlawhashmismatch')
    with np.load(path) as z:
        if 'arithmetic_returns' in z:result['endpoint']=('terminal',Law.build(z['arithmetic_returns'],z['weights']))
        if 'atoms' in z:result['endpoint']=('opening_gap' if name=='V17_GIFT_0855_anchored_opening_gap' else 'terminal',Law.build(z['atoms'],z['weights']))
        if 'annualized_volatility' in z:result['volatility']=('rv',Law.build(z['annualized_volatility'],z['weights']))
        if 'log_daily' in z:result['derived_endpoint']=('terminal',Law.build(np.expm1(z['log_daily'].sum(axis=1)),z['weights']))
        if 'ohlc_log_relative' in z or 'ohlc_log_ticks' in z:
            from research.nifty_forecast_v23.paths import profile
            p=z['ohlc_log_relative'].astype(float) if 'ohlc_log_relative' in z else z['ohlc_log_ticks'].astype(float)*float(row['tick']);w=z['weights'] if 'weights' in z else np.full(len(p),1/len(p))
            for field,values in profile(p).items():
                if field in ['terminal','rv','range','drawdown','path_high','path_low']:result[field]=(field,Law.build(values,w))
    if not result:raise PipelineFailure('BLOCKED BY REPLAY','Unrecognizedoriginalissuedlawformat')
    return result,[dict(file=path.relative_to(ROOT).as_posix(),sha256=expected)]

def legacy_score(row,official):
    from research.nifty_forecast_v23.paths import profile
    target=row['target_sessions'][-1];reference=float(row['reference_close']);actual=np.log(np.array([official[d] for d in row['target_sessions']])/reference)[None,:,:]
    observed={k:float(v[0]) for k,v in profile(actual).items()};observed['opening_gap']=float(np.expm1(actual[0,0,0]));laws,sources=legacy_laws(row);out={}
    for name,(field,law) in laws.items():
        y=observed[field];mean=law.moments()[0];q=law.quantiles([.1,.9]);item=dict(target=field,actual=y,mean=mean,mae=abs(mean-y),crps=law.crps(y),cover80=bool(q[0]<=y<=q[1]),width80=float(q[1]-q[0]))
        if field in ['terminal','opening_gap']:
            item.update(score(law,y,len(row['target_sessions'])))
            if row.get('version')=='V4':
                original=Distribution(law.atoms,law.weights).score(y);item.update({k:original[k] for k in ['brier','log_loss','crps','p','predicted_mean']});item['metric_policy']='OriginalV4Distribution.scorepreserved'
        if field=='rv' and 'transition_threshold' in row:
            cut=float(row['transition_threshold']);p=float(law.weights[law.atoms>=cut].sum());event=y>=cut;item.update(expansion_probability=p,expansion_event=bool(event),expansion_brier=(p-event)**2)
        out[name]=item
    return out,sources

def resolve(ledger):
    at=pd.Timestamp.now(tz='Asia/Kolkata');folder=RUN/'forward/settlements';completed=[];blocked=[]
    original_v5=root_for(5)/'experimental-forecasts.json';book=json.loads(original_v5.read_text())['forecasts']
    for r in ledger['original_issues']:
        if r.get('version')!='V5' or r.get('realized_return') is not None or at<pd.Timestamp(r['target']+'T18:00:00+05:30'):continue
        key=r['key'];path=folder/(r['target']+'-V5-'+key+'.json')
        if path.exists():completed.append(path.relative_to(ROOT).as_posix());continue
        try:
            official,receipt=outcome(r['target'],r['reference_session'],r['target_sessions']);reference=float(official[r['reference_session']][3])
            if abs(reference-r['reference_close'])>.05:raise PipelineFailure('BLOCKED BY DATA','Originalreferenceclosemismatch')
            # The original V5 issue hash is checked against its actual saved
            # file; no reconstructed replacement forecast can settle it.
            if sha(original_v5)!=r['issue_hash']:raise PipelineFailure('BLOCKED BY REPLAY','OriginalV5issuefilehashmismatch')
            x=book[key];dist=Distribution(x['atoms'],x['weights']);y=float(official[r['target']][3]/reference-1);scores=dist.score(y)
            payload=dict(settled_at_utc=now(),classification='Authoritativeoriginaltargetsettlement;originalissueunchanged',version='V5',key=key,issue_hash=r['issue_hash'],original_law_file=original_v5.relative_to(ROOT).as_posix(),reference_session=r['reference_session'],reference_close=reference,target=r['target'],target_sessions=r['target_sessions'],official_close=float(official[r['target']][3]),actual_return=y,outcome_receipt=dict(file=receipt.relative_to(ROOT).as_posix(),sha256=sha(receipt)),scores={k:float(scores[k]) for k in ['brier','log_loss','crps','p','predicted_mean']},orders=0)
            exclusive(path,payload);completed.append(path.relative_to(ROOT).as_posix())
        except (PipelineFailure,KeyError,ValueError) as exc:blocked.append(dict(key=key,state=getattr(exc,'state','BLOCKED BY REPLAY'),reason=str(exc)))
    for r in ledger['original_issues']:
        if r.get('version')=='V5' or r.get('realized_return') is not None:continue
        name=r.get('model') or r.get('name') or r.get('key');days=r.get('target_sessions',[])
        if not days or name=='V17_GIFT_0855_anchored_opening_gap':continue # original opening settlement already preserved exactly
        target=days[-1]
        if at<pd.Timestamp(target+'T18:00:00+05:30'):continue
        label=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()[:12];path=folder/(target+'-legacy-'+label+'.json')
        if path.exists():completed.append(path.relative_to(ROOT).as_posix());continue
        try:
            official,receipt=outcome(target,r['reference_session'],days)
            if abs(float(official[r['reference_session']][3])-r['reference_close'])>.05:raise PipelineFailure('BLOCKED BY DATA','Originallegacyreferenceclosemismatch')
            scores,law_sources=legacy_score(r,official)
            exclusive(path,dict(settled_at_utc=now(),classification='Settlement/projectionsofauthenticoriginalissuedlaw;nonewforecast',model=name,version=r.get('version') or 'V23',original_issue_record_sha256=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest(),target=target,target_sessions=days,law_sources=law_sources,outcome_receipt=dict(file=receipt.relative_to(ROOT).as_posix(),sha256=sha(receipt)),scores=scores,orders=0));completed.append(path.relative_to(ROOT).as_posix())
        except (PipelineFailure,KeyError,ValueError) as exc:blocked.append(dict(model=name,state=getattr(exc,'state','BLOCKED BY REPLAY'),reason=str(exc)))
    # Newly issued V26 panel laws use their exact saved return/event targets.
    for issue in sorted((RUN/'forward/issues').glob('*.json')) if (RUN/'forward/issues').exists() else []:
        doc=json.loads(issue.read_text())
        for r in doc['forecasts']:
            target=r['target_sessions'][-1];tag=sha(issue)[:12]+'-'+r['model']+'-'+str(r['horizon']);path=folder/(target+'-'+tag+'.json')
            if path.exists() or at<pd.Timestamp(target+'T18:00:00+05:30'):continue
            try:
                official,receipt=outcome(target,r['reference_session'],r['target_sessions']);ref=float(official[r['reference_session']][3]);close=np.array([ref,*[official[d][3] for d in r['target_sessions']]]);returns=np.diff(np.log(close));actual=float(close[-1]/ref-1)
                with np.load(ROOT/r['file']) as z:
                    i=r['law_index'];o=z['offsets'];law=Law(z['atoms'][o[i]:o[i+1]],z['weights'][o[i]:o[i+1]])
                if sha(ROOT/r['file'])!=r['sha256']:raise PipelineFailure('BLOCKED BY REPLAY','Issuedlawhashchanged')
                if r.get('kind')=='Bernoulli_expansion_and_point_volatility':
                    rv=float(np.sqrt(252*np.mean(returns**2)));actual=float(rv>=1.25*r['risk']['trailing_horizon_rms']);sc=score(law,actual,r['horizon']);p=r['risk']['expansion_probability'];sc['event_brier']=(p-actual)**2;sc['event_log_loss']=-float(np.log(max(p if actual else 1-p,1e-5)));sc['volatility_mae']=abs(rv-r['risk']['point_volatility'])
                else:sc=score(law,actual,r['horizon'])
                exclusive(path,dict(settled_at_utc=now(),issue_file=issue.relative_to(ROOT).as_posix(),issue_sha256=sha(issue),model=r['model'],horizon=r['horizon'],target=target,actual=actual,scores=sc,outcome_receipt=dict(file=receipt.relative_to(ROOT).as_posix(),sha256=sha(receipt)),orders=0));completed.append(path.relative_to(ROOT).as_posix())
            except (PipelineFailure,KeyError,ValueError) as exc:blocked.append(dict(model=r['model'],state=getattr(exc,'state','BLOCKED BY REPLAY'),reason=str(exc)))
    result=dict(checked_at_utc=now(),settlements=completed,blocked=blocked,original_issues_preserved=17,orders=0);emit(RUN/'forward/settlement-status.json',result);return result
