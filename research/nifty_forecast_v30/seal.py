from .common import *
import ast,shutil,re,urllib.parse

def dependencies():
    queue=list((ROOT/'research/nifty_forecast_v30').glob('*.py'));seen=set()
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
    if (OUT/'manifest.json').exists():raise RuntimeError('Already sealed')
    required=['README.md','registration.json','validation/fixed-rule-verdicts.csv','validation/reselection-ranks.csv','verification/independent-numerics.json','verification/timing-coherence-invariance.json','verification/band-anchor-timing-repair.json','verification/metric-definitions.json','verification/component-definition.json','operations/status.json','prospective/frozen-candidate.json','scores/exposed-controls-C.csv.gz','calibration/RV-PIT-histogram.csv']
    for name in required:assert (OUT/name).exists(),name
    for name in ['conditional-refit-nulls.csv','target-specific-nulls.csv']:
        t=read_csv(OUT/'validation'/name);assert t.world.nunique()==99 and len(t)==7920
    # Source/frozen-output integrity is checked at the final boundary, not assumed.
    before=read_csv(OUT/'audit/predecessor-before.csv');integrity=[]
    for q in before.itertuples():
        actual=sha(ROOT/q.path) if (ROOT/q.path).exists() else 'MISSING';integrity.append(dict(path=q.path,unchanged=actual==q.sha256,expected=q.sha256,actual=actual))
    assert all(q['unchanged'] for q in integrity);write('verification/predecessor-integrity.csv',pd.DataFrame(integrity))
    old=read_csv(V28/'risk/path-hashes.csv').set_index(['day','model']).path_sha256.to_dict();students=[]
    for p in sorted((OUT/'parents').glob('*.npz')):
        z=np.load(p)
        for key,model in [('Student_EGARCH','Student6_EGARCH'),('Student_GJR','Student6_GJR')]:
            h=hashlib.sha256(np.ascontiguousarray(z[key][:,:21]).tobytes()).hexdigest();assert h==old[p.stem,model];students.append(dict(day=p.stem,model=model,exact_prefix_hash=True,sha256=h))
    write('verification/student-parent-hashes.csv',pd.DataFrame(students))
    code=dependencies();sources=[]
    for p in code:
        rel=p.relative_to(ROOT);own=rel.parts[1]=='nifty_forecast_v30';dest=target('code_snapshot/'+('/'.join(rel.parts[2:]) if own else 'prior/'+rel.as_posix()));shutil.copyfile(p,dest);sources.append(dict(path=rel.as_posix(),role='V30code' if own else 'transitivepriorcode',bytes=p.stat().st_size,sha256=sha(p)))
    data=[V25/'database/daily-observations.csv',V25/'models/preparation.joblib',V26/'database/preparation.joblib',V26/'database/intraday-minute-quotes.npz',V26/'transitions/gaussian-monthly-fits.json',V28/'risk/path-hashes.csv',V28/'risk/path-cases.csv.gz',V29/'database/clock-snapshots.csv.gz',V29/'risk/common-paths.npz',V29/'risk/origin-states.csv',V29/'risk/path-index.csv',V29/'manifest.json',ROOT/'artifacts/nifty_forecast_v12/2026-11-24/run-001/publication-source-receipts.json',ROOT/'artifacts/nifty_forecast_v12/2026-11-24/run-001/daily-options-audit.csv']
    for p in data:
        if p.exists():sources.append(dict(path=p.relative_to(ROOT).as_posix(),role='frozen2025–Nov17primary/sourceaudit',bytes=p.stat().st_size,sha256=sha(p)))
    write('source-inventory.csv',pd.DataFrame(sources))
    save('environment.json',dict(created_utc=now(),numpy=np.__version__,pandas=pd.__version__,seed=SEED,primary_bounds=['2025-01-01','2026-11-17'],literal_clock_parser='Explicitclock/cutoffdtype=str; no mixednumerictextinferencemasks',threads=1,source_vintage='Frozenretrospectivearchives; no newly acquired postfreezeobservationsinfits'))
    files=['scores/future-C.csv.gz','scores/term-bands.csv.gz','scores/fixed-A-remaining-B.csv.gz','scores/direction-neutral.csv.gz','scores/completed-filter-control.csv','scores/term-controls-C.csv.gz','scores/exposed-controls-C.csv.gz','scores/overnight-regular-components.csv.gz']
    counts={name:len(read_csv(OUT/name)) for name in files};v=read_csv(OUT/'validation/fixed-rule-verdicts.csv');guard=json.loads((OUT/'verification/timing-coherence-invariance.json').read_text());ops=json.loads((OUT/'operations/status.json').read_text());candidate=json.loads((OUT/'prospective/frozen-candidate.json').read_text())
    save('completion.json',dict(completed_utc=now(),state='COMPLETE — EXPLORATORY RESEARCH ONLY',hypotheses=6,original_origins={'weekly':265,'monthly':217},C_matched_1500={'weekly':263,'monthly':217},C_completed_1815={'weekly':265,'monthly':217},case_rows=counts,primary_RV_comparisons=len(v),all_gates_pass=int(v.all_gates_pass.sum()),RV_null_worlds=99,target_specific_null_worlds=99,candidate_status=candidate['status'],predecessor_entries_unchanged=len(integrity),exact_original_path_prefix_hashes=530+len(students)+len(read_csv(OUT/'verification/exposed-control-hashes.csv')),fitted_states=guard['fitted_states'],code_files_snapshotted=len(code),source_inventory_entries=len(sources),new_operational_forecasts=0,new_orders=0,scheduler_changes=0,runtime_files_unchanged=ops['runtime_unchanged'],figures_reviewed=['future-risk.png','known-vs-future.png','term-structure.png','two-sided-risk.png'],band_diagnostic_timing_error_repaired=True,primary_fitted_parameters_and_continuous_RV_forecasts_changed_by_repair=False))
    links=[]
    for p in list(OUT.glob('*.md'))+[ROOT/'NIFTY_V30_RESEARCH.md']:
        for dest in re.findall(r'!?\[[^\]]*\]\(([^\n]+?)\)',p.read_text(encoding='utf-8')):
            dest=dest.strip('<>').split('#')[0]
            if not dest or '://' in dest:continue
            q=(p.parent/urllib.parse.unquote(dest)).resolve();valid=q.exists() or q==OUT/'manifest.json';links.append(dict(source=p.name,target=dest,exists=valid))
    write('verification/local-links.csv',pd.DataFrame(links));assert all(q['exists'] for q in links),[q for q in links if not q['exists']]
    listed=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='manifest.json']
    manifest=dict(sealed_utc=now(),files=listed,file_count=len(listed),total_bytes=sum(q['bytes'] for q in listed),registration_sha256=sha(OUT/'registration.json'),root_index_sha256=sha(ROOT/'NIFTY_V30_RESEARCH.md'),local_links=len(links),rule='Allfilesexceptmanifestitself; sealedwritersrejectmutations')
    target('manifest.json').write_text(json.dumps(clean(manifest),indent=2,allow_nan=False),encoding='utf-8');assert all(sha(OUT/q['path'])==q['sha256'] for q in listed)
    print('SEALEDV30',len(listed),'files+manifest;',len(links),'links;',len(integrity),'predecessorentriesunchanged; bytes',manifest['total_bytes'],flush=True)

if __name__=='__main__':main()
