from .common import *
import ast,shutil,re,urllib.parse,platform,scipy,joblib,matplotlib
def dependencies():
 queue=list((ROOT/'research/nifty_forecast_v32').glob('*.py'));seen=set()
 while queue:
  p=queue.pop().resolve()
  if p in seen or not p.exists():continue
  seen.add(p);package='.'.join(p.relative_to(ROOT).with_suffix('').parts).rsplit('.',1)[0]
  for node in ast.walk(ast.parse(p.read_text(encoding='utf-8-sig'))):
   if not isinstance(node,ast.ImportFrom):continue
   mod='.'.join(package.split('.')[:len(package.split('.'))-node.level+1]+([node.module] if node.module else [])) if node.level else node.module or ''
   if not mod.startswith('research.'):continue
   for name in [mod,*[mod+'.'+a.name for a in node.names if a.name!='*']]:
    q=ROOT/(name.replace('.','/')+'.py')
    if q.exists():queue.append(q)
 return sorted(seen)
def main():
 assert not (OUT/'manifest.json').exists()
 for name in ['README.md','registration.json','autopsy/complete.json','verification/numerics.json','verification/guards.json','verification/high-resolution-audit.json','validation/nulls.csv','validation/joint-nulls.csv','candidate.json','models/marginal-law-index.csv.gz','operations/status.json']:assert (OUT/name).exists(),name
 old=read_csv(OUT/'audit/predecessor-before.csv');checks=[]
 for q in old.itertuples():
  p=ROOT/q.path;actual=sha(p) if p.exists() else 'MISSING';checks.append(dict(path=q.path,unchanged=actual==q.sha256,expected=q.sha256,actual=actual))
 assert all(q['unchanged'] for q in checks);write('verification/predecessor-integrity.csv',pd.DataFrame(checks));sources=[];code=dependencies()
 for p in code:
  rel=p.relative_to(ROOT);own=rel.parts[1]=='nifty_forecast_v32';dest=target('code_snapshot/'+('/'.join(rel.parts[2:]) if own else 'prior/'+rel.as_posix()));shutil.copyfile(p,dest);sources.append(dict(path=rel.as_posix(),role='V32' if own else 'transitiveprior',sha256=sha(p),bytes=p.stat().st_size))
 for p in [V31/'manifest.json',V31/'database/daily.csv',V31/'database/original-populations.csv',V31/'database/clock-snapshots.csv.gz',V31/'registration-frozen-scales.csv',V31/'scores/C.csv.gz',V25/'models/preparation.joblib',V26/'database/preparation.joblib',V26/'transitions/gaussian-monthly-fits.json',V30/'models/parameters.csv']:
  sources.append(dict(path=p.relative_to(ROOT).as_posix(),role='frozen-source',sha256=sha(p),bytes=p.stat().st_size))
 write('source-inventory.csv',pd.DataFrame(sources));candidate=json.loads((OUT/'candidate.json').read_text());assert all(sha(ROOT/'research/nifty_forecast_v32'/n)==h for n,h in candidate['code_hashes'].items())
 null=read_csv(OUT/'validation/nulls.csv');jn=read_csv(OUT/'validation/joint-nulls.csv');assert len(null)==7920 and len(jn)==7920 and null.world.nunique()==99;ver=read_csv(OUT/'validation/verdicts.csv');ops=json.loads((OUT/'operations/status.json').read_text());num=json.loads((OUT/'verification/numerics.json').read_text());counts={n:len(read_csv(OUT/'scores'/n)) for n in ['static.csv.gz','conditional.csv.gz','highres-static.csv.gz','highres-conditional.csv.gz']}
 save('environment.json',dict(utc=now(),python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,joblib=joblib.__version__,matplotlib=matplotlib.__version__,seed=SEED,threads=1,primary_bounds=['2025-01-01','2026-11-17']))
 save('completion.json',dict(utc=now(),state='COMPLETE — EXPOSED RETROSPECTIVE RESEARCH',hypotheses=3,original_origins={'weekly':265,'monthly':217},case_counts=counts,autopsy_parent_cases=1924,autopsy_side_cases=3848,primary_cells=len(ver),qualified=int(ver.all_gates_pass.sum()),candidate=candidate['status'],null_worlds=99,marginal_null_rows=len(null),joint_null_rows=len(jn),independent_scores=num['scores'],max_score_error=num['max_CDF_error'],exact_highres_parent_origins=265,nested_scenarios=[512,1024,2048,4096,8192],predecessor_entries_unchanged=len(checks),runtime_files_unchanged=ops['runtime_unchanged'],code_files_snapshotted=len(code),agent_forecasts=0,orders=0,scheduler_changes=0,figures_reviewed=['static.png','coverage.png','convergence.png']))
 links=[]
 for p in list(OUT.glob('*.md'))+[ROOT/'NIFTY_V32_RESEARCH.md']:
  for dest in re.findall(r'!?\[[^\]]*\]\(([^\n]+?)\)',p.read_text(encoding='utf-8')):
   dest=dest.strip('<>').split('#')[0]
   if not dest or '://' in dest:continue
   q=(p.parent/urllib.parse.unquote(dest)).resolve();links.append(dict(source=p.name,target=dest,exists=q.exists() or q==OUT/'manifest.json'))
 write('verification/local-links.csv',pd.DataFrame(links));assert all(q['exists'] for q in links),[q for q in links if not q['exists']]
 files=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='manifest.json'];manifest=dict(utc=now(),files=files,file_count=len(files),total_bytes=sum(q['bytes'] for q in files),root_index_sha256=sha(ROOT/'NIFTY_V32_RESEARCH.md'),rule='Allfilesexceptmanifestitself; sealedwritersrejectmutation');target('manifest.json').write_text(json.dumps(clean(manifest),indent=2,allow_nan=False),encoding='utf-8');assert all(sha(OUT/q['path'])==q['sha256'] for q in files);print('SEALEDV32',len(files),'files;',len(checks),'priorentriesunchanged;',len(links),'links;',manifest['total_bytes'],'bytes',flush=True)
if __name__=='__main__':main()
