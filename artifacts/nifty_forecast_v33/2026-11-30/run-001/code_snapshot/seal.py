"""Final non-operational custody seal; cannot mutate a completed V33 run."""
from .common import *
import ast,shutil,re

def main():
    assert not (OUT/'manifest.json').exists()
    from .reports import TITLES
    required=[f'V33_{k}.md' for k in TITLES]+['README.md','candidate.json','intake-registration.json','candidate-registration.json','environment.json','source-lineage.csv','audit/custody.json','audit/validation.json','audit/scenario-validation.json','audit/null-replay.json','audit/forecast-schema-checks.csv','audit/expiry-correction.json','audit/protocol-deviations.json','audit/D4-target-scope.json','examples/forecast-schema.json','scenarios/laws.npz','nulls/all-worlds.csv','nulls/all-development.csv','evaluation/GIFT7-strict-strong-parents.csv']
    assert all((OUT/n).is_file() for n in required),[n for n in required if not (OUT/n).is_file()]
    ranks=read(OUT/'nulls/all-worlds.csv');assert set(ranks.world)==set(range(100));assert ranks.groupby('world').size().eq(72).all();dev=read(OUT/'nulls/all-development.csv');assert dev.groupby('world').size().eq(95).all()
    candidate=json.loads((OUT/'candidate.json').read_text());assert candidate['qualified_cells']==0 and candidate['primary_cells']==72
    c=json.loads((OUT/'audit/custody.json').read_text());assert c['unchanged']==c['predecessors_checked'];assert c['orders']==c['new_operational_forecasts']==c['scheduler_modifications']==c['credential_reads']==0
    n=json.loads((OUT/'audit/null-replay.json').read_text());assert n['max_gain_error']<1e-10 and n['max_development_error']<1e-10
    sv=json.loads((OUT/'audit/scenario-validation.json').read_text());assert sv['valid_candles'] and sv['compounding_error']<1e-12
    assert read(OUT/'audit/forecast-schema-checks.csv').shape[0]==12
    # Verify new supplements have no future expiry/publication and use only frozen dates.
    exp=read(OUT/'database/option-expiry-availability.csv');assert exp.live_valid.all() and (exp.release_ns<=exp.decision_ns).all();assert exp.day.between(FIRST,FREEZE).all()
    av=read(OUT/'database/global-all-availability.csv.gz');assert (av[av.eligible].available_ns<=av[av.eligible].decision_ns).all()
    examples=list((OUT/'examples').glob('2026-*.json'));assert len(examples)==12
    source=[]
    for p in sorted((ROOT/'research/nifty_forecast_v33').glob('*.py')):
      ast.parse(p.read_text(encoding='utf-8-sig'));q=target('code_snapshot/'+p.name);shutil.copy2(p,q);source.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),snapshot=q.relative_to(OUT).as_posix()))
    save('code_snapshot/index.json',source)
    # All report links, including the two final seal files, must resolve at completion.
    linkrows=[]
    for p in OUT.glob('*.md'):
      for link in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if '://' in link or link.startswith('#'):continue
        q=(p.parent/link.split('#')[0]).resolve();ok=q.exists() or q in [OUT/'manifest.json',OUT/'completion.json'];assert ok,(p.name,link);linkrows.append(dict(report=p.name,link=link,ok=ok))
    write('audit/final-report-links.csv',pd.DataFrame(linkrows))
    receipts={s:json.loads((OUT/f'models/{s}-receipt.json').read_text()) for s in ['core','clocks','groups']};sc=json.loads((OUT/'scenarios/receipt.json').read_text());pop=read(OUT/'database/populations.csv')
    payload=[p for p in OUT.rglob('*') if p.is_file()];save('completion.json',dict(utc=now(),version=33,status='COMPLETE',research_only=True,frozen_scope=[FIRST,FREEZE],development_end=DEV_END,confirmation=['2026-01-01',FREEZE],all_data_research_exposed=True,narrative_reports=len(TITLES),required_categories_completed=32,final_questions_answered=23,official_sessions=466,clock_rows=6524,clocks=CLOCKS,feature_heads=18,primary_candidate_cells=72,qualified_cells=0,null_worlds=99,world0_exact=True,primitive_distributions=sum(r['forecasts'] for r in receipts.values()),joint_laws=sc['laws'],joint_atoms=sc['scenario_atoms'],joint_scores=sc['scores'],barrier_scores=sc['barrier_scores'],examples=12,predecessors_unchanged=c['unchanged'],code_files=len(source),total_files_including_manifest=len(payload)+2,no_orders=True,no_new_operational_forecasts=True,no_scheduler_changes=True,no_credential_reads=True,no_2027_targets=True,limitations=['Research-exposed history, not independent validation.','Original delivery receipts and exactGIFTalias rolls unavailable.','Next-live-expiry correction and GIFT-only strict-support studies are secondary, outside original99worldselectionfamily.','Exact daily freefloat weights and historical intraday option/dealer/flow data unavailable.','Inner earliest fit31labels vsregistered32 and actualnoncircular-start permutation disclosed.','Strictcomplete375minute joint-target subpopulation and calendar special-sessions distinguished.'],reproduce='README.md; use a fresh output directory and exact frozen source hashes.'))
    files=[]
    for p in sorted(OUT.rglob('*')):
      if p.is_file():files.append(dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
    rootindex=ROOT/'NIFTY_V33_RESEARCH.md';save('manifest.json',dict(version=33,sealed_utc=now(),hash_algorithm='SHA256',self_excluded=True,files=files,source_code=source,root_index=dict(path=rootindex.relative_to(ROOT).as_posix(),sha256=sha(rootindex)),predecessor_custody='audit/predecessor-after.csv',bytes=sum(f['bytes'] for f in files)))
    # Read only after seal. No writer is called below.
    actual=list(p for p in OUT.rglob('*') if p.is_file());print(json.dumps(dict(status='SEALED',files=len(actual),bytes=sum(p.stat().st_size for p in actual),reports=len(TITLES),null_worlds=99,primary_cells=72,qualified=0,predecessors_unchanged=c['unchanged']),indent=2),flush=True)
if __name__=='__main__':main()
