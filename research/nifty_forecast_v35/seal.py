"""Final payload checks and SHA256 sealing; rerun as verify only after sealing."""
from .common import *
import ast,platform,re,shutil,sys,importlib.metadata as metadata

def verify():
    m=json.loads((OUT/'manifest.json').read_text());errors=[]
    for r in m['files']:
      p=OUT/r['path']
      if not p.is_file() or sha(p)!=r['sha256'] or p.stat().st_size!=r['bytes']:errors.append(r['path'])
    for r in m['external_files']:
      p=ROOT/r['path']
      if not p.is_file() or sha(p)!=r['sha256']:errors.append(r['path'])
    for r in m.get('frozen_sources',[]):
      p=ROOT/r['path']
      if not p.is_file() or sha(p)!=r['sha256']:errors.append(r['path'])
    if '--full-custody' in sys.argv:
      from concurrent.futures import ThreadPoolExecutor
      records=read(OUT/'audit/predecessor-before.csv').to_dict('records')
      def intact(r):
        p=ROOT/r['path'];return p.is_file() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256']
      with ThreadPoolExecutor(max_workers=8) as pool:ok=list(pool.map(intact,records))
      assert all(ok),'A predecessor changed after before-custody';print('Final read-only predecessor verification:',len(ok),'unchanged',flush=True)
    actual={p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file() and p.name!='manifest.json'};expected={r['path'] for r in m['files']};assert actual==expected,(actual-expected,expected-actual);assert not errors,errors
    docs=list(OUT.rglob('*.md'))+[ROOT/r['path'] for r in m['external_files'] if r['path'].endswith('.md')]
    for p in docs:
      for href in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if not href.startswith(('https:','http:','#')):assert (p.parent/href.split('#')[0]).resolve().exists(),(p,href)
    print('V35 sealed manifest verified:',len(m['files']),'payload files,',len(m['external_files']),'external code files,',sum(r['bytes'] for r in m['files']),'bytes',flush=True)

def run():
    assert not (OUT/'manifest.json').exists();code=Path(__file__).resolve().parent
    for p in sorted(code.glob('*.py')):
      ast.parse(p.read_text(encoding='utf-8'));shutil.copy2(p,target('code/research/nifty_forecast_v35/'+p.name))
    packages={}
    for name in ['numpy','pandas','scipy','scikit-learn','matplotlib']:
      packages[name]=metadata.version(name)
    save('environment.json',dict(python=sys.version,executable=sys.executable,platform=platform.platform(),packages=packages,seed=SEED,BLAS_threads=1,OMP_threads=1,bytecode_disabled=True,code_snapshot='code/research/nifty_forecast_v35',reproduction='python -m research.nifty_forecast_v35.reproduce --output artifacts/nifty_forecast_v35/reproduction-001',current_scope='Historical 2025-01-01 through2026-11-17; research-exposed; no prospective or trading claim'))
    # Read every JSON/CSV/NPZ payload, not just filenames; no pickle arrays or duplicate JSON keys.
    schema=[]
    def unique_pairs(pairs):
      d={}
      for k,v in pairs:
        assert k not in d,('Duplicate JSON key',k);d[k]=v
      return d
    seal_metadata={'audit/final-schema-checks.csv','audit/report-link-checks.csv','audit/final-QA.json','audit/figure-review.json'}
    for p in sorted(OUT.rglob('*')):
      if not p.is_file():continue
      if p.relative_to(OUT).as_posix() in seal_metadata:continue
      if p.suffix=='.json':
        obj=json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique_pairs);schema.append(dict(path=p.relative_to(OUT).as_posix(),kind='JSON',shape=str(len(obj))))
      elif p.suffix=='.npz':
        with np.load(p,allow_pickle=False) as z:
          for key in z.files:
            a=z[key];assert a.dtype!=object;schema.append(dict(path=p.relative_to(OUT).as_posix()+'#'+key,kind='NPZ',shape=str(a.shape)))
      elif p.name.endswith('.csv') or p.name.endswith('.csv.gz'):
        a=read(p);assert a.columns.is_unique;schema.append(dict(path=p.relative_to(OUT).as_posix(),kind='CSV',shape=str(a.shape)))
    write('audit/final-schema-checks.csv',pd.DataFrame(schema));inv=json.loads((OUT/'report-inventory.json').read_text());assert len(inv['files'])==22 and inv['final_questions']==18;answers=json.loads((OUT/'final-questions.json').read_text());assert [r['number'] for r in answers]==list(range(1,19));links=[];files=list(OUT.rglob('*.md'))
    if OUT==CANONICAL.resolve():files += [ROOT/'NIFTY_V35_RESEARCH.md',ROOT/'NIFTY_RESEARCH_KNOWLEDGE_BASE.md']
    for p in files:
      for href in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if href.startswith(('https:','http:','#')):continue
        targetpath=(p.parent/href.split('#')[0]).resolve();pending=targetpath in [OUT/'manifest.json',OUT/'audit/final-QA.json'];exists=targetpath.exists();assert exists or pending,(p,href);links.append(dict(document=str(p.relative_to(ROOT)),target=href,exists_before_seal=exists,planned_seal_metadata=pending))
    write('audit/report-link-checks.csv',pd.DataFrame(links));findings=read(OUT/'knowledge/findings-register.csv');assert len(findings)==62;coverage=read(OUT/'knowledge/version-coverage-V1-V35.csv');assert len(coverage)==35;primary=read(OUT/'evidence/primary-final.csv');assert len(primary)==6 and not primary.passes_all_registered_gates.any();validation=json.loads((OUT/'audit/validation.json').read_text());custody=json.loads((OUT/'audit/custody.json').read_text());assert validation['all_checks_passed'] and custody['changed']==0
    figure_names=['expansion-benchmarks','primary-evidence','calibration-by-target','timing-fixed-budget','HAR-extensions'];comparison=[]
    if OUT!=CANONICAL.resolve():
      comparison=[dict(figure=name,identical_to_manually_reviewed_canonical=sha(OUT/('figures/'+name+'.png'))==sha(CANONICAL/('figures/'+name+'.png'))) for name in figure_names];assert all(r['identical_to_manually_reviewed_canonical'] for r in comparison),'Changed reproduced figures require a fresh render review before sealing'
    save('audit/figure-review.json',dict(exports=5,review_mode='Manually viewed local PNGs' if OUT==CANONICAL.resolve() else 'PNG hashes identical to manually reviewed canonical exports',figures=figure_names,reproduction_comparison=comparison,formats=['PNG','SVG'],checked='Axes, labels, source population, units, uncertainty and secondary status; no clipped labels or unreadable required data.',limits='Static scientific figures; data tables provide exact values.'))
    save('audit/final-QA.json',dict(utc=now(),ready_within_reviewed_scope=True,share_with_caveats='Research-exposed historical evidence; approximate conditional worlds; no qualified primary replacement or operational promotion.',required_artifact_categories=22,final_answers=18,structured_schema_entries=len(schema),markdown_links_checked=len(links),manifest_link_created_last=True,substantive_validation_checks=validation['checks'],predecessor_records_unchanged=custody['unchanged'],findings_records=len(findings),negative_records=len(read(OUT/'knowledge/negative-findings-register.csv')),versions=35,primary_hypotheses=6,qualified_primary=0,figures=5))
    for name in seal_metadata:
      p=OUT/name
      if p.suffix=='.json':json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique_pairs)
      else:read(p)
    payload=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob('*')) if p.is_file()];external=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(code.glob('*.py'))]
    if OUT==CANONICAL.resolve():external += [dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in [ROOT/'NIFTY_V35_RESEARCH.md']]
    # Last mutation. target() must refuse all subsequent canonical writes.
    sources=read(OUT/'source-dependencies.csv')[['path','bytes','sha256']].to_dict('records');sources.append(dict(path=(V34/'manifest.json').relative_to(ROOT).as_posix(),bytes=(V34/'manifest.json').stat().st_size,sha256=sha(V34/'manifest.json')))
    save('manifest.json',dict(version='V35',run='2026-11-30/run-001' if OUT==CANONICAL.resolve() else str(OUT.relative_to(ROOT)),utc=now(),sealed=True,files=payload,external_files=external,frozen_sources=sources,bytes=sum(r['bytes'] for r in payload),custody='audit/custody.json',validation='audit/final-QA.json',limitations='All historical observations exposed; local file custody is not external exchange certification. Conditional nulls fix protected sources/parents. No production/operational/trading changes.'))
    refused=False
    try:target('audit/forbidden-write.txt')
    except RuntimeError:refused=True
    assert refused and not (OUT/'audit/forbidden-write.txt').exists();verify()

if __name__=='__main__':
    verify() if len(sys.argv)>1 and sys.argv[1]=='verify' else run()
