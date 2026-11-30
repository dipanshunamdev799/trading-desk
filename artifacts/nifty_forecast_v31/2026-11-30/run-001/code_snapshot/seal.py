from .common import *
import ast,shutil,re,urllib.parse,platform
import scipy,joblib,matplotlib

def dependencies():
    queue=list((ROOT/'research/nifty_forecast_v31').glob('*.py'));seen=set()
    while queue:
      p=queue.pop().resolve()
      if p in seen or not p.exists():continue
      seen.add(p);module='.'.join(p.relative_to(ROOT).with_suffix('').parts);package=module.rsplit('.',1)[0]
      for node in ast.walk(ast.parse(p.read_text(encoding='utf-8-sig'))):
       if not isinstance(node,ast.ImportFrom):continue
       if node.level:base=package.split('.')[:len(package.split('.'))-node.level+1];mod='.'.join(base+([node.module] if node.module else []))
       else:mod=node.module or ''
       if not mod.startswith('research.'):continue
       for name in [mod,*[mod+'.'+a.name for a in node.names if a.name!='*']]:
        q=ROOT/(name.replace('.','/')+'.py')
        if q.exists():queue.append(q)
    return sorted(seen)

def main():
    assert not (OUT/'manifest.json').exists()
    required=['README.md','registration.json','registration-frozen-scales.csv','replay/complete.json','verification/timing-and-constraints.json','verification/independent-numerics.json','verification/kernel-equivalence.json','verification/null-state-replay.json','verification/exact-parent-source-checks.csv','verification/exact-fallback-and-restoration.json','verification/metric-definitions.json','validation/conditional-nulls.csv','validation/fixed-rule-verdicts.csv','prospective/frozen-candidate.json','operations/status.json','verification/scenario-convergence.csv']
    for name in required:assert (OUT/name).exists(),name
    old=read_csv(OUT/'audit/predecessor-before.csv');check=[]
    for q in old.itertuples():
      p=ROOT/q.path;actual=sha(p) if p.exists() else 'MISSING';check.append(dict(path=q.path,unchanged=actual==q.sha256,expected=q.sha256,actual=actual))
    assert all(x['unchanged'] for x in check);write('verification/predecessor-integrity.csv',pd.DataFrame(check))
    sources=[];code=dependencies()
    for p in code:
      rel=p.relative_to(ROOT);own=rel.parts[1]=='nifty_forecast_v31';dest=target('code_snapshot/'+('/'.join(rel.parts[2:]) if own else 'prior/'+rel.as_posix()));shutil.copyfile(p,dest);sources.append(dict(path=rel.as_posix(),role='V31' if own else 'transitiveprior',bytes=p.stat().st_size,sha256=sha(p)))
    for p in [V30/'manifest.json',V30/'registration.json',V30/'database/daily.csv',V30/'database/clock-snapshots.csv.gz',V30/'database/original-populations.csv',V30/'models/parameters.csv',V30/'models/completed-filter-receipts.csv',V30/'scores/future-C.csv.gz',V25/'models/preparation.joblib',V26/'database/preparation.joblib',V26/'transitions/gaussian-monthly-fits.json',ROOT/'artifacts/nifty_forecast_v12/2026-11-24/run-001/publication-source-receipts.json']:
      sources.append(dict(path=p.relative_to(ROOT).as_posix(),role='Frozen source; no postfreeze observations',bytes=p.stat().st_size,sha256=sha(p)))
    write('source-inventory.csv',pd.DataFrame(sources))
    candidate=json.loads((OUT/'prospective/frozen-candidate.json').read_text());assert all(sha(ROOT/'research/nifty_forecast_v31'/name)==digest for name,digest in candidate['code_hashes'].items()),'Candidate code hashes stale'
    null=read_csv(OUT/'validation/conditional-nulls.csv');assert null.world.nunique()==99 and len(null)==1584;v=read_csv(OUT/'validation/fixed-rule-verdicts.csv');scores=read_csv(OUT/'scores/C.csv.gz');guard=json.loads((OUT/'verification/timing-and-constraints.json').read_text());ops=json.loads((OUT/'operations/status.json').read_text());num=json.loads((OUT/'verification/independent-numerics.json').read_text())
    save('environment.json',dict(created_utc=now(),python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,joblib=joblib.__version__,matplotlib=matplotlib.__version__,platform=platform.platform(),seed=SEED,threads=1,primary_bounds=['2025-01-01','2026-11-17'],clocks='Literalstring clocks, allCSV readers forceclock/cutoffdtype=str',source_vintage='Retrospectivefrozenarchives; not genuineoldvendorreceipts'))
    save('completion.json',dict(completed_utc=now(),state='COMPLETE — EXPLORATORY RESEARCH ONLY',hypotheses=3,original_origins={'weekly':265,'monthly':217},eligible_1500={'weekly':263,'monthly':217},eligible_1815={'weekly':265,'monthly':217},C_score_rows=len(scores),primary_score_rows=int(scores.horizon.isin(PRIMARY).sum()),band_rows=len(read_csv(OUT/'scores/bands.csv.gz')),primary_cells=len(v),H1_H2_all_gates_pass=int(v.all_gates_pass.sum()),H3_pass=int(v.H3_transfer_pass.sum()),candidate_status=candidate['status'],conditional_null_worlds=99,null_rows=len(null),fitted_states=guard['fitted_states'],original_V30_refreshed_hashes=265,V30_replay_error=json.loads((OUT/'replay/complete.json').read_text())['max_score_error'],independent_score_checks=num['scalar_scores'],predecessor_entries_unchanged=len(check),runtime_files_unchanged=ops['runtime_unchanged'],code_files_snapshotted=len(code),new_operational_forecasts=0,new_orders=0,scheduler_changes=0,figures_reviewed=['joint-gains.png','mean-restoration.png','two-sides.png','lifetime.png']))
    links=[]
    for p in list(OUT.glob('*.md'))+[ROOT/'NIFTY_V31_RESEARCH.md']:
      for dest in re.findall(r'!?\[[^\]]*\]\(([^\n]+?)\)',p.read_text(encoding='utf-8')):
       dest=dest.strip('<>').split('#')[0]
       if not dest or '://' in dest:continue
       q=(p.parent/urllib.parse.unquote(dest)).resolve();valid=q.exists() or q==OUT/'manifest.json';links.append(dict(source=p.name,target=dest,exists=valid))
    write('verification/local-links.csv',pd.DataFrame(links));assert all(x['exists'] for x in links),[x for x in links if not x['exists']]
    files=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='manifest.json'];manifest=dict(sealed_utc=now(),files=files,file_count=len(files),total_bytes=sum(q['bytes'] for q in files),root_index_sha256=sha(ROOT/'NIFTY_V31_RESEARCH.md'),rule='Allfilesexceptthismanifest; writersrejectsealedruns')
    target('manifest.json').write_text(json.dumps(clean(manifest),indent=2,allow_nan=False),encoding='utf-8');assert all(sha(OUT/q['path'])==q['sha256'] for q in files);print('SEALED V31',len(files),'files;',len(check),'priorentries unchanged;',len(links),'links;',manifest['total_bytes'],'bytes',flush=True)

if __name__=='__main__':main()
