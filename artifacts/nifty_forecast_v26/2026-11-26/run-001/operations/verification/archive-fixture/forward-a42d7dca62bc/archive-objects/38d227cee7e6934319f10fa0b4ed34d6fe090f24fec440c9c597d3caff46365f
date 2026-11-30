"""Dated public corporate source probes, with no silent freeze-date extension."""
import gzip,time,io
from urllib.parse import urlencode
import requests
from .native_weekly import HOME,save_local
from .common import *

def acquire_corporate(decision_date='2026-11-26',completed='2026-11-25'):
    if not FREEZE<completed<decision_date<=LAST:raise ValueError('Invalid completed/decision scope')
    destination=HOME/'sources'/decision_date;destination.mkdir(parents=True,exist_ok=True)
    first=(pd.Timestamp(FREEZE)+pd.Timedelta(days=1)).strftime('%d-%m-%Y')
    tasks=[('announcements','corporate-announcements',dict(index='equities',from_date=first,to_date=pd.Timestamp(decision_date).strftime('%d-%m-%Y'))),
        ('integrated-results','integrated-filing-results',dict(index='equities',from_date=first,to_date=pd.Timestamp(decision_date).strftime('%d-%m-%Y')))]
    receipts=[]
    for name,api,params in tasks:
        path=destination/(name+'.json.gz')
        if path.exists():
            receipt=json.loads((destination/(name+'.receipt.json')).read_text());receipts.append(receipt);continue
        url='https://www.nseindia.in/api/'+api+'?'+urlencode(params)
        receipt=dict(source=name,url=url,sent_at_utc=now())
        try:
            r=requests.get(url,headers={'User-Agent':'Mozilla/5.0','Accept':'application/json','Referer':'https://www.nseindia.in/'},timeout=(7,18))
            receipt.update(status=r.status_code,received_at_utc=now(),server_date=r.headers.get('Date'))
            if r.ok:
                obj=r.json();path.write_bytes(gzip.compress(r.content,mtime=0))
                receipt.update(file=str(path.relative_to(ROOT)),sha256=sha(path),response_type=type(obj).__name__,rows=len(obj) if isinstance(obj,list) else len(obj.get('data',[])),reported_total=obj.get('totalCount') if isinstance(obj,dict) else None)
        except (requests.RequestException,ValueError) as e:receipt['error']=type(e).__name__
        (destination/(name+'.receipt.json')).write_text(json.dumps(receipt,indent=2),encoding='utf-8');receipts.append(receipt);time.sleep(.3)
    save_local('corporate-source-probes.json',dict(decision_date=decision_date,completed_session=completed,receipts=receipts,
        source_coverage='Fresh release clocks are filtered by the requested08:55 snapshot. Retrievals made after09:10 remain dry-run only.',issued=False))
    print('Weekly corporate source probes:',[(r['source'],r.get('status'),r.get('rows')) for r in receipts],flush=True)
    return receipts

if __name__=='__main__':acquire_corporate()
