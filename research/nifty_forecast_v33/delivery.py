"""Research deliverable QA and documented deviations; no model changes."""
from .common import *
import re

def protocol_notes():
    save('audit/protocol-deviations.json',dict(utc=now(),research_exposed=True,items=[dict(item='Minimum inner fit at outer n40/41',registered='Inner minimum32',executed='cut=max(32,floor(.8n)); one-date embargo leaves31inner-training labels at the first2case sizes, then>=32. The same executed rule is repeated in99worldselection.',scope='Development warmup; no pre2025data or future labels; no postresult parameter change.'),dict(item='Null block boundaries',registered='Circular date-block permutations',executed='Whole21/42blocks permuted within development/confirmation and minute-support strata, leftovers retained; no random circular starting rotation.',scope='Conditional dependence-preserving permutation, not upstream market simulation.'),dict(item='Option expiry interpretation',registered='EODstrike concentrations',executed='Original primary is priorfront activity, including expired-nextday contracts; nextlive reconstruction is separately registered/scored as exposed source-quality correction.',scope='Both retained; correctedsecondary is outside original null family and cannot qualify.'),dict(item='CSVclock and nullsupport repairs',registered='Categorical clocks and exactactualselectionreplay',executed='Clockdtype enforced; nonstandard-minute daily training support restored, allaffected nulls rerun and World0matched.',scope='No hypothesis, seed or selection-budget expansion; failedvalidation outputs preserved.')],qualification='No candidate qualifies; this is not a pristine preregistered trial.'))

def schema():
    import jsonschema
    files=sorted((OUT/'examples').glob('2026-*.json'));records=[json.loads(p.read_text()) for p in files];assert len(records)==12
    def infer(values,key=''):
      non=[v for v in values if v is not None]
      if not non:return dict(type=['number','null'])
      v=non[0]
      if isinstance(v,dict):
        keys=list(v);s=dict(type='object',properties={k:infer([t.get(k) for t in non],k) for k in keys},required=keys,additionalProperties=False)
      elif isinstance(v,list):
        items=[q for t in non for q in t];s=dict(type='array',items=infer(items) if items else {})
      elif isinstance(v,bool):s=dict(type='boolean')
      elif isinstance(v,(int,float)):
        s=dict(type='number')
        if key.startswith('probability') or key in ['up','down','trend','range_bound','reversal','gap_continuation','gap_reversal']:s.update(minimum=0,maximum=1)
      else:s=dict(type='string')
      if len(non)<len(values):s['type']=[s['type'],'null'] if isinstance(s['type'],str) else s['type']
      return s
    s=infer(records);s.update({'$schema':'https://json-schema.org/draft/2020-12/schema','title':'V33 historical replay coherent daily forecast','description':'Research only; no operational issue. Metadata, source freshness, probabilities, prices, risk, behavior and noncausal explanation.'});save('examples/forecast-schema.json',s);validator=jsonschema.Draft202012Validator(s);checks=[]
    for p,r in zip(files,records):
      errors=list(validator.iter_errors(r));assert not errors,(p,errors);assert r['metadata']['historical_replay'] and not r['metadata']['operational_issue'];issue=pd.Timestamp(r['metadata']['issue_timestamp'])
      for a in r['metadata']['source_freshness']:
        if a['available_timestamp'] is not None:assert pd.Timestamp(a['available_timestamp'])<=issue
      for k,v in r['direction'].items():assert v is None or 0<=v<=1
      for k in ['close_quantiles','high_quantiles','low_quantiles']:
        v=r['prices'][k];qs=sorted(v,key=float);assert all(v[qs[j]]<=v[qs[j+1]] for j in range(len(qs)-1))
      for q in r['prices']['close_quantiles']:assert r['prices']['low_quantiles'][q]<=r['prices']['close_quantiles'][q]<=r['prices']['high_quantiles'][q]
      checks.append(dict(file=p.relative_to(OUT).as_posix(),schema_valid=True,probabilities_valid=True,quantiles_ordered=True,source_clock_valid=True,operational_issue=False))
    write('audit/forecast-schema-checks.csv',pd.DataFrame(checks));print('Twelve detailed forecast schemas validated',flush=True)

def tidy_text(s):
    # Preserve links, inline code and numeric source tables exactly; edit only prose spacing.
    out=[]
    fixes={'nextsession':'next session','samesession':'same session','sameclock':'same clock','nextforecast':'next forecast','sourcequality':'source quality','familymaximum':'family maximum','nullrank':'null rank','selectedridge':'selected_ridge','selectedtree':'selected_tree','bestsingle':'best_single','equalpool':'equal_pool','fullperiod':'full period','postresult':'post-result','actualregisteredselection':'actual registered selection','pastonly':'past-only','properrisklaw':'proper risk law','highlow':'high/low','GIFTforopen':'GIFT for open','DataSources':'Data sources','dayone':'day one'}
    for line in s.splitlines():
      if line.startswith(('|','![','```','~~~')):out.append(line);continue
      chunks=re.split(r'(`[^`]*`|!?\[[^\]]*\]\([^)]*\))',line)
      for j in range(0,len(chunks),2):
        p=chunks[j]
        for a,b in fixes.items():p=p.replace(a,b)
        protected={}
        def keep(m):
          key='PROTECTED'+chr(65+len(protected)//26)+chr(65+len(protected)%26)+'TOKEN';protected[key]=m.group();return key
        p=re.sub(r'\b(?:V\d+|D\d+|H\d+|EMA\d+|SMA\d+|RV\d+|RSI\d+|ADX\d+|ATR\d+)\b',keep,p)
        p=re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])|(?<=%)(?=[A-Za-z])',' ',p);p=re.sub(r'(?<=[a-z])(?=[A-Z])',' ',p);p=re.sub(r'(?<=[.!?])(?=[A-Za-z])',' ',p)
        p=re.sub(r'\b(EMA|SMA|RV|RSI|ADX|ATR|V|D|H)\s+(\d+)',r'\1\2',p)
        for a,b in protected.items():p=p.replace(a,b)
        chunks[j]=p
      out.append(''.join(chunks))
    return '\n'.join(out)+'\n'

def prose():
    checks=[]
    for p in OUT.glob('*.md'):
      if p.name=='MISSION.md':continue
      before=p.read_text(encoding='utf-8');after=tidy_text(before);oldlinks=re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',before);newlinks=re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',after);assert oldlinks==newlinks
      target(p.name).write_text(after,encoding='utf-8');checks.append(dict(file=p.name,links_preserved=True,chars=len(after)))
    write('audit/report-prose-checks.csv',pd.DataFrame(checks));print('Report prose/links checked',len(checks),flush=True)

def links():
    rows=[]
    for p in OUT.glob('*.md'):
      for link in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if '://' in link or link.startswith('#'):continue
        q=(p.parent/link.split('#')[0]).resolve();pending=q.name in ['manifest.json','completion.json'];ok=q.exists() or pending;rows.append(dict(report=p.name,link=link,exists_or_pending_seal=ok));assert ok,(p,link)
    write('audit/report-link-checks.csv',pd.DataFrame(rows));print('Local report links checked',len(rows),flush=True)
if __name__=='__main__':
    import sys;dict(protocol=protocol_notes,schema=schema,prose=prose,links=links)[sys.argv[1]]()
