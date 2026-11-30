"""Read-only source capture and settlement; never alter an earlier issue."""
import sys
from urllib.parse import quote
import requests
from .common import *
from .laws import Law,score

def credential():
    sys.path.insert(0,str(ROOT/'backend'))
    try:
        from app.config import get_settings,Settings
        value=get_settings().upstox_analytics_token
        # This restored checkout uses a repository-root .env by default, while
        # the restored read-only research credential is in ignored backend/.env.
        if not value and (ROOT/'backend/.env').is_file():
            value=Settings(_env_file=str(ROOT/'backend/.env')).upstox_analytics_token
        return value.get_secret_value() if hasattr(value,'get_secret_value') else value
    except (ImportError,ValueError,AttributeError):
        return None

def capture(url,name,headers=None,session=None):
    http=session or requests
    receipt=dict(url=url,sent_at_utc=now())
    try:
        response=http.get(url,headers=headers or {'User-Agent':'Mozilla/5.0','Accept':'application/json'},timeout=(7,15))
        receipt.update(status=response.status_code,received_at_utc=now(),server_date=response.headers.get('Date'))
        if response.ok:
            path=OUT/f'forward/raw/{name}-{pd.Timestamp.now(tz="UTC").strftime("%H%M%S%f")}.json'
            path.parent.mkdir(parents=True,exist_ok=True)
            body=response.json()
            path.write_text(json.dumps(body),encoding='utf-8')
            receipt.update(file=str(path.relative_to(OUT)),sha256=sha(path))
            return body,receipt
    except (requests.RequestException,ValueError) as error:
        receipt.update(error=type(error).__name__)
    return None,receipt

def main():
    register()
    old=read('forward-ledger.json',V23)
    issues=old['original_issues']+old['inherited_v19']+old['inherited_v20']+old['new_issues']
    assert len(issues)==17 and len(old['new_issues'])==4
    protected=[]
    for record in old['new_issues']:
        assert sha(V23/record['law_file'])==record['law_sha256']
        protected.append(dict(model=record['model'],issue_sha256=hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest(),law=record['law_file'],law_sha256=record['law_sha256']))
    save('forward/preserved-v23-ledger.json',old)
    at=pd.Timestamp.now(tz='Asia/Kolkata')
    receipts=[];official=None
    for host in ['https://www.nseindia.com','https://www.nseindia.in']:
        with requests.Session() as session:
            try:
                session.get(host,headers={'User-Agent':'Mozilla/5.0'},timeout=(4,6))
            except requests.RequestException:
                pass
            body,receipt=capture(host+'/api/allIndices','nse-all-indices',session=session)
            receipts.append(receipt)
            if body:
                rows=[r for r in body.get('data',[]) if r.get('index')=='NIFTY 50' or r.get('indexSymbol')=='NIFTY 50']
                date=body.get('timestamp',body.get('time'))
                try:
                    source_time=pd.Timestamp(date,tz='Asia/Kolkata') if pd.Timestamp(date).tzinfo is None else pd.Timestamp(date).tz_convert('Asia/Kolkata')
                    if len(rows)==1 and source_time.date()==at.date() and source_time.hour*60+source_time.minute>=560:
                        value=float(rows[0].get('open',0))
                        if value>0:official=dict(day=at.date().isoformat(),open=value,source_timestamp=source_time.isoformat(),receipt=receipt)
                except (ValueError,TypeError,AttributeError):
                    pass
            if official:break
    auth=credential()
    broker=None
    if auth:
        body,receipt=capture('https://api.upstox.com/v2/market-quote/quotes?instrument_key='+quote('NSE_INDEX|Nifty 50',safe=''),'upstox-nifty-quote',{'User-Agent':'Mozilla/5.0','Accept':'application/json','Authorization':'Bearer '+auth})
        receipts.append(receipt)
        if body and isinstance(body.get('data'),dict):
            rows=list(body['data'].values())
            if len(rows)==1:broker=dict(open=rows[0].get('ohlc',{}).get('open'),timestamp=rows[0].get('timestamp'),receipt=receipt)
    settlements=[]
    gift=next(r for r in old['new_issues'] if r['model']=='V17_GIFT_0855_anchored_opening_gap')
    if official and official['day']=='2026-11-26':
        if broker and broker.get('open') is not None:
            assert abs(float(broker['open'])-official['open'])<=.05,'Opening source mismatch'
        with np.load(V23/gift['law_file'],allow_pickle=False) as z:
            law=Law.build(z['atoms'],z['weights'])
        gap=official['open']/gift['reference_close']-1
        settlement=dict(model=gift['model'],classification='genuine original 08:55 forecast; opening outcome only',
            issued_at=gift['issued_at'],decision_cutoff=gift['decision_cutoff'],target_sessions=gift['target_sessions'],
            reference_close=gift['reference_close'],realized_open=official['open'],realized_gap=gap,verified_source=official,
            recorded_at_utc=now(),original_law_sha256=gift['law_sha256'],**score(law,gap,1))
        assert abs(settlement['p']-gift['p_up'])<1e-12
        settlements.append(settlement)
    late=[]
    for model,h in [('exact_v14',5),('v18_corporate_native',5),('omit_latest_21_training_origins',5),('anchor_asymmetry',5),
                    ('exact_v14',21),('v19_position_native',21),('smooth5',21),('anchor_aggregate_position',21),('V22 domestic correction',5),('V22 foreign-tail mixture',21)]:
        late.append(dict(model=model,horizon=h,cutoff='2026-11-26T09:10:00+05:30',status='missed before V24 research began; no backdated forecast'))
    save('forward/source-receipts.json',dict(checked_at=now(),has_readonly_market_credential=bool(auth),receipts=receipts,official_open=official,broker_open=broker))
    save('forward-ledger.json',dict(checked_at_utc=now(),preserved_issues=17,legacy_and_v19_v20_count=13,genuine_v23_count=4,
        predecessor_ledger_sha256=sha(V23/'forward-ledger.json'),preserved_v23_issue_laws=protected,settlements=settlements,new_issues=[],
        native_missed_cutoff=late,legacy_november26='Pending close and original 18:00 IST outcome guard; opening settlement does not mature V5 weekly forecasts.',
        opening_settlement_status='resolved from official current-session opening mark' if settlements else 'unresolved: no authoritative same-date opening mark passed the source check',
        maximum_authorized_target=LAST,orders_used=0))
    print('Preserved 17 issues; opening settlements:',len(settlements),'; read-only source responses:',[(r.get('status'),r.get('error')) for r in receipts],flush=True)

if __name__=='__main__':
    main()
