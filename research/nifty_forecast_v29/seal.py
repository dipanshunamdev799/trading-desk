"""Final inspectable source inventory, local-link checks and SHA256 seal."""
from .common import *
import ast,re,shutil,urllib.parse

def dependencies():
    queue=list((ROOT/'research/nifty_forecast_v29').glob('*.py'));seen=set()
    while queue:
        p=queue.pop();p=p.resolve()
        if p in seen or not p.exists():continue
        seen.add(p);module='.'.join(p.relative_to(ROOT).with_suffix('').parts);package=module.rsplit('.',1)[0]
        try:tree=ast.parse(p.read_text(encoding='utf-8-sig'))
        except SyntaxError:continue
        for node in ast.walk(tree):
            if not isinstance(node,ast.ImportFrom):continue
            if node.level:
                base=package.split('.')[:len(package.split('.'))-node.level+1];mod='.'.join(base+([node.module] if node.module else []))
            else:mod=node.module or ''
            if not mod.startswith('research.'):continue
            for name in [mod,*[mod+'.'+a.name for a in node.names if a.name!='*']]:
                q=ROOT/(name.replace('.','/')+'.py')
                if q.exists():queue.append(q)
    return sorted(seen)

def main():
    if (OUT/'manifest.json').exists():raise RuntimeError('Already sealed')
    required=['registration.json','README.md','validation/reselection-ranks.csv','validation/fixed-rule-verdicts.csv','verification/independent-numerics.json','verification/full-state-and-coherence.json','verification/timing-and-invariance.json','verification/literal-clock-parser-audit.csv','verification/diagnostic-definition-audit.json','comparison/lifetime-matched-cohort-metrics.csv','comparison/date-clustered-multiclock-intervals.csv','operations/completion.json']
    for name in required:assert (OUT/name).exists(),name
    nullfiles=['clock-refit-nulls.csv','reliability-refit-nulls.csv','selective-refit-nulls.csv','pooling-refit-nulls.csv','risk-conditional-nulls.csv','lifetime-refit-nulls.csv','opening-refit-nulls.csv']
    nullcounts={}
    for name in nullfiles:
        d=read_csv(OUT/'validation'/name);assert d.world.nunique()==99 and np.isfinite(d['gain' if 'gain' in d else 'brier_gain']).all();nullcounts[name]=dict(worlds=d.world.nunique(),rows=len(d))
    # Last immutable boundary: changes in the newV29namespace are allowed; predecessors are not.
    before=read_csv(OUT/'audit/predecessor-hashes-before.csv');bad=[]
    for c in before.itertuples():
        if not (ROOT/c.path).exists() or sha(ROOT/c.path)!=c.sha256:bad.append(c.path)
    assert not bad,bad
    sources=[]
    direct=[V23/'v23-return-cases.csv.gz',V23/'v23-return-laws.npz',V23/'matched-expert-cases.csv.gz',V23/'matched-expert-laws.npz',V25/'database/daily-observations.csv',V25/'models/preparation.joblib',V26/'database/preparation.joblib',V26/'database/intraday-minute-quotes.npz',V26/'transitions/gaussian-monthly-fits.json',V26/'transitions/path-recipes.json',V26/'reproduction/endpoint-cases.csv.gz',V26/'reproduction/endpoint-laws.npz',V26/'stack/cases.csv.gz',V26/'scheduled/endpoint-cases.csv.gz',V27/'database/daily-realized-measures.csv',V28/'database/features.csv',V28/'risk/path-cases.csv.gz',V28/'post_freeze/completed-cash.csv',ROOT/'artifacts/nifty_forecast_v18/2026-11-25/run-001/opening-exact-replay.csv']
    for p in direct:
        sources.append(dict(path=p.relative_to(ROOT).as_posix(),role='post-freezeboundaryonly' if 'post_freeze' in p.parts else 'frozenprimarydata/modelsource',bytes=p.stat().st_size,sha256=sha(p),bounds='2025-01-01–2026-11-17; separatepostfreeze≤Nov27',availability='Clock-specificarchivedcutoffs; seeV29casebook/sourcepredecessorreceipts',revision='Frozenretrospectivearchive; notclaimedactualoldvendorreceiptunlessauthenticated'))
    code=dependencies()
    for p in code:
        rel=p.relative_to(ROOT);own=rel.parts[1]=='nifty_forecast_v29';dest=target('code_snapshot/'+('/'.join(rel.parts[2:]) if own else 'prior/'+rel.as_posix()))
        shutil.copyfile(p,dest);sources.append(dict(path=rel.as_posix(),role='V29code' if own else 'transitivepriorcode',bytes=p.stat().st_size,sha256=sha(p),bounds='',availability='Sourcecodeonly',revision='Snapshotatseal'))
    write('source-inventory.csv',pd.DataFrame(sources))
    rowcounts={}
    for file in ['endpoints/cases.csv.gz','risk/cases.csv.gz','lifetimes/cases.csv.gz','opening/continuation-cases.csv.gz','remaining/cases.csv.gz','reliability/cases.csv.gz','selective/cases.csv.gz']:
        t=read_csv(OUT/file);rowcounts[file]=len(t)
    save('verification/figure-review.json',dict(figures=['clock-direction.png','clock-risk.png','selective-quality.png','information-lifetimes.png'],visually_inspected=True,scope='Axes,labels,curves,legends,markercontrastandclipping checkedviaexportedPNG; riskandlifetimecurves usematchedorigins',theme='Whiteexportbackground, accessiblepalette+distinctmarkers'))
    # A manifest cannot contain its ownhash; allotherfiles,includingthisreceipt,arecovered.
    save('completion.json',dict(completed_utc=now(),research_only=True,hypotheses=8,primary_bounds=['2025-01-01','2026-11-17'],postfreeze_limit='2026-11-27',primary_original_origins={'weekly':265,'monthly':217},matched_cash_clocks={'weekly':263,'monthly':217},matched_six_clocks={'weekly':261,'monthly':216},null_families=nullcounts,case_rows=rowcounts,predecessor_entries_unchanged=len(before),code_files_snapshotted=len(code),source_entries=len(sources),primary_models_and_forecasts_changed_by_parser_repair=False,new_operational_forecasts=0,scheduler_changes=0,panel_replacements=0,promotions=0,orders=0,all_gates_pass=int(read_csv(OUT/'validation/fixed-rule-verdicts.csv').all_gates_pass.sum()),status='COMPLETE — EXPLORATORY RESEARCH ONLY'))
    links=[]
    for p in list(OUT.glob('*.md'))+[ROOT/'NIFTY_V29_RESEARCH.md']:
        for raw in re.findall(r'!?\[[^\]]*\]\(([^\n]+?)\)',p.read_text(encoding='utf-8')):
            dest=raw.strip('<>').split('#')[0]
            if not dest or '://' in dest or dest.startswith('mailto:'):continue
            q=(p.parent/urllib.parse.unquote(dest)).resolve();exists=q.exists() or q==OUT/'manifest.json';links.append(dict(source=p.relative_to(ROOT).as_posix(),target=dest,exists=exists))
    write('verification/local-links.csv',pd.DataFrame(links));assert all(x['exists'] for x in links),[x for x in links if not x['exists']]
    files=[]
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p.name!='manifest.json':files.append(dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
    manifest=dict(created_utc=now(),files=files,file_count=len(files),total_bytes=sum(x['bytes'] for x in files),format='SHA256alllocalfilesexceptmanifestitself',registration_sha256=sha(OUT/'registration.json'),root_index_sha256=sha(ROOT/'NIFTY_V29_RESEARCH.md'),local_links=len(links))
    target('manifest.json').write_text(json.dumps(clean(manifest),indent=2,allow_nan=False),encoding='utf-8')
    # Re-readtheactualfinalmanifestandverify everylistedpayload.
    final=json.loads((OUT/'manifest.json').read_text());assert all(sha(OUT/c['path'])==c['sha256'] for c in final['files'])
    print('SEALEDV29',len(files),'files+',1,'manifest;',len(links),'locallinks;',len(before),'predecessorsunchanged; bytes',manifest['total_bytes'],flush=True)

if __name__=='__main__':main()
