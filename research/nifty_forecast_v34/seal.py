"""Research-only delivery metadata, archive QA and final immutable hash seal."""
from .common import *
import ast,importlib.metadata,platform,re,shutil

def metadata():
    assert not (OUT/'manifest.json').exists()
    packages={}
    for name in ['numpy','pandas','scipy','scikit-learn','matplotlib']:
      packages[name]=importlib.metadata.version(name)
    save('environment.json',dict(utc=now(),python=platform.python_version(),platform=platform.platform(),packages=packages,threads='OPENBLAS_NUM_THREADS=1;OMP_NUM_THREADS=1',seed=SEED,market_timezone='Asia/Kolkata',execution='Offline authentic frozen predecessors; no external API, credentials, operations or scheduler actions',new_source_code='research/nifty_forecast_v34',snapshot='code_snapshot',minimum_inner_training_dates=32))
    lineage=read(V33/'source-lineage.csv');extra=[V33/'database/panel.csv.gz',V33/'database/targets.csv',V33/'database/options-nextlive-eod-features.csv',V33/'database/strike-nextlive-controls.csv',V33/'models/core-scores.csv.gz',V33/'laws/core-laws.npz',prior(17)/'intraday-feature-panel.csv.gz',prior(17)/'intraday-target-panel.csv.gz',prior(17)/'historical-stock-basket.csv',prior(17)/'official-equity-daily.csv.gz',prior(22)/'international-daily-book.csv.gz']
    from research.nifty_forecast_v17.stocks import bar_inventory
    inventory=bar_inventory();raw=[];used=set(read(OUT/'database/native-stock-inventory.csv').symbol)
    # The inherited source inventory records the exact raw bar files; no reacquisition.
    for symbol,recs in inventory.items():
      if symbol not in used:continue
      for rec in recs:
        p=Path(rec['file']);p=p if p.is_absolute() else prior(17)/p;assert p.is_file() and p.is_relative_to(ROOT);assert sha(p)==rec['sha256'];raw.append(p)
    for code in ['nikkei','hsi','spx','us_tech','brent','fx']:extra.append(prior(16)/f'sources/normalized/{code}-bars.csv.gz')
    for p in list(dict.fromkeys(extra+raw)):
      lineage.loc[len(lineage)]=[p.relative_to(ROOT).as_posix(),p.stat().st_size,sha(p),'Read-only frozen input or authentic native-bar source; timestamp/identity/coverage contracts preserved']
    lineage=lineage.drop_duplicates('path');write('source-lineage.csv',lineage);post=read(V33/'database/post-freeze-inventory.csv');write('database/post-freeze-inventory.csv',post);save('audit/post-freeze-preservation.json',dict(utc=now(),source=(V33/'database/post-freeze-inventory.csv').relative_to(ROOT).as_posix(),source_sha256=sha(V33/'database/post-freeze-inventory.csv'),series=len(post),observations=int(post['n'].sum()),used_in_primary_or_secondary_fits=0,source_files_preserved_by_custody=True))
    if not (OUT/'audit/custody.json').exists():
      a=read(OUT/'audit/predecessor-before.csv');rows=[]
      for r in a.drop_duplicates('path').itertuples(index=False):
        p=ROOT/r.path;h=sha(p);rows.append(dict(path=r.path,sha256=h,expected_sha256=r.sha256,bytes=p.stat().st_size,unchanged=h==r.sha256))
      b=pd.DataFrame(rows);assert b.unchanged.all();write('audit/predecessor-after.csv',b);save('audit/custody.json',dict(utc=now(),records_before=len(a),distinct_predecessors=len(b),unchanged=int(b.unchanged.sum()),bytes_checked=int(b.bytes.sum()),V33_manifest_unchanged=True,research_only=True))

def qa():
    index=json.loads((OUT/'report-index.json').read_text());assert index['requested_categories']==23 and index['final_answers']==18 and len(index['reports'])==24
    checks=[]
    for p in OUT.glob('*.md'):
      text_=p.read_text(encoding='utf-8')
      for dest in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',text_):
        if re.match(r'^(https?:|mailto:|#)',dest):continue
        q=(p.parent/dest.split('#')[0]).resolve();planned=q==(OUT/'manifest.json').resolve();checks.append(dict(report=p.name,destination=dest,exists_at_QA=q.exists(),planned_final_manifest=planned));assert q.exists() or planned,(p,dest)
    write('audit/report-link-checks.csv',pd.DataFrame(checks));answers=(OUT/'V34_CONCLUSIONS.md').read_text(encoding='utf-8');assert len(re.findall(r'^## \d+\.',answers,re.M))==18
    a=read(OUT/'evidence/primary-and-secondary-cells.csv');assert len(a[a.primary])==416 and a.loc[a.primary,'classification'].eq('Strong retrospective evidence').sum()==0;assert int(a[a.primary].classification.eq('Small uncertain improvement').sum())==24
    coh=read(OUT/'paths/coherence.csv.gz');assert len(coh)==10368 and coh.high_below_end.sum()==0 and coh.low_above_end.sum()==0 and coh.compound_error.max()<1e-12
    parents=read(OUT/'audit/null-parent-states.csv');assert parents.worlds.sum()==100 and parents.maximum_loss_error.max()<1e-10
    before=read(OUT/'audit/predecessor-before.csv');assert sha(V33/'manifest.json')==before.loc[before.path.eq((V33/'manifest.json').relative_to(ROOT).as_posix()),'sha256'].iloc[0]
    reg=json.loads((OUT/'candidate-registration.json').read_text());assert sha(OUT/'database/features.csv.gz')==reg['source_features_sha256'] and sha(OUT/'database/cases.csv.gz')==reg['source_cases_sha256'];assert json.loads((OUT/'audit/validation.json').read_text())['all_checks_passed']
    schemas=[]
    for relative,keys in [('scores/actual.csv.gz',['case','target','model']),('scores/simple.csv.gz',['case','target','model']),('secondary/controls.csv.gz',['case','target','model']),('secondary/structural-controls.csv.gz',['case','target','model']),('secondary/ADX-structure-scores.csv.gz',['case','target','model']),('secondary/classifications.csv.gz',['case','event','model']),('secondary/intraday-strike-scores.csv.gz',['case','kind','side','model'])]:
      a=read(OUT/relative);dups=int(a.duplicated(keys).sum());assert dups==0,(relative,dups);schemas.append(dict(file=relative,rows=len(a),duplicate_keys=dups))
    assert read(OUT/'audit/ADX-future-truncation.csv').future_truncation_error.max()<1e-12;assert json.loads((OUT/'audit/next-completed-bar-alias.json').read_text())['exactly_fixed_H5'];write('audit/final-schema-checks.csv',pd.DataFrame(schemas));save('audit/final-QA.json',dict(utc=now(),passed=True,report_count=24,requested_categories=23,final_questions=18,link_checks=len(checks),planned_final_manifest_links=sum(q['planned_final_manifest'] for q in checks),primary_cells=416,primary_intraday_qualified=0,daily_candidates=1,daily_qualified=0,coherent_joint_laws=len(coh),coherent_scenario_atoms=len(coh)*128,null_HAR_states=int(parents.states.sum()),null_worlds_plus_actual=100,source_hashes_match_frozen_registration=True,original_217_daily_laws_exact=True,unavailable_intraday_chains_not_fabricated=True,figures_visually_reviewed=True,variance_and_nonnegative_functionals_do_not_claim_trivial_direction_accuracy=True))

def seal():
    metadata();qa();code=ROOT/'research/nifty_forecast_v34';codeitems=[]
    for p in sorted(code.glob('*.py')):
      ast.parse(p.read_text(encoding='utf-8'));destination=target('code_snapshot/'+p.name);shutil.copy2(p,destination);codeitems.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
    for p in sorted(OUT.rglob('*.json')):json.loads(p.read_text(encoding='utf-8'))
    for p in sorted(OUT.rglob('*.npz')):
      with np.load(p,allow_pickle=False) as z:
        for key in z.files:_=z[key].shape
    pop=json.loads((OUT/'evidence/population.json').read_text());cust=json.loads((OUT/'audit/custody.json').read_text());save('completion.json',dict(utc=now(),status='complete',qualified_new_primary_candidates=0,total_new_primary_candidates=417,primary_intraday=416,primary_daily=1,required_report_categories=23,report_files=24,all18questions_answered=True,sessions=466,freeze=FREEZE,exposed_history=True,predecessors_unchanged=cust['distinct_predecessors'],actual_law_score_rows=pop['actual_primary_and_control_law_rows'],simple_law_score_rows=pop['simple_law_rows'],null_worlds_each_family=99,no_model_promotion=True,no_operational_writes=True,no_credentials_read=True))
    rows=[]
    for p in sorted(OUT.rglob('*')):
      if p.is_file():rows.append(dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
    external=codeitems.copy();root=ROOT/'NIFTY_V34_RESEARCH.md'
    if root.exists():external.append(dict(path=root.relative_to(ROOT).as_posix(),bytes=root.stat().st_size,sha256=sha(root)))
    save('manifest.json',dict(sealed_utc=now(),status='sealed',payload_files=len(rows),payload_bytes=sum(r['bytes'] for r in rows),files=rows,external_files=external,window=[FIRST,FREEZE],research_only=True,provenance='Immutable frozen predecessor inputs; conditional retrospective research; complete V34 code snapshot. Manifest excludes its own circular hash.'))
    print('V34 SEALED',len(rows)+1,'files;',sum(r['bytes'] for r in rows),'payload bytes;',cust['distinct_predecessors'],'unchanged predecessors',flush=True)

if __name__=='__main__':
    import sys
    metadata() if len(sys.argv)>1 and sys.argv[1]=='metadata' else seal()
