"""Final source/report/custody verification and immutable V28 manifest."""
import ast,importlib.metadata,re,shutil,subprocess,sys,platform
from .study_20261130 import *
from .reports_20261130 import NAMES


def main():
    if (OUT/'manifest.json').exists():raise RuntimeError('Preserve sealed V28')
    for name in NAMES:assert (OUT/f'V28_{name}.md').is_file(),name
    op=read('operations/completion.json');assert op['checks_passed']==28 and op['checks_failed']==0
    for rel,h in op['reports'].items():assert sha(OUT/rel)==h
    assert sha(ROOT/op['source']['file'])==op['source']['sha256']
    reg=read('registration.json')
    for rel,digest in reg['source_hashes'].items():assert sha(ROOT/rel)==digest,rel
    old_checks=[]
    for version in [24,25,26,27]:
        roots=[ROOT/f'artifacts/nifty_forecast_v{version}/2026-11-26/run-001']
        if version==27:roots.append(V27REVIEW)
        for base in roots:
            manifest=json.loads((base/'manifest.json').read_text(encoding='utf-8-sig'))
            for group in ['files','code','related_files']:
                for x in manifest.get(group,[]):
                    p=(ROOT if group in ['code','related_files'] else base)/x['path']
                    old_checks.append(dict(run=base.relative_to(ROOT).as_posix(),group=group,path=x['path'],passed=p.is_file() and sha(p)==x['sha256']))
    assert all(x['passed'] for x in old_checks)
    write('verification/predecessor-integrity.csv',pd.DataFrame(old_checks))
    git=subprocess.run(['git','diff','--name-only','HEAD'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.splitlines();assert not git
    snapshot=target('code_snapshot');snapshot.mkdir(exist_ok=True)
    files=sorted((ROOT/'research/nifty_forecast_v28').glob('*.py'))
    for p in files:
        ast.parse(p.read_text(encoding='utf-8'));shutil.copy2(p,snapshot/p.name)
    env=dict(recorded_at_utc=now(),python=sys.version,platform=platform.platform(),packages={p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy','scikit-learn','joblib','matplotlib']})
    save('environment-receipt.json',env)
    links='\n'.join(f'{i+1}. [V28 — {n.replace("_"," ").title()}](V28_{n}.md)' for i,n in enumerate(NAMES))
    readme=f'''# NIFTY V28 — executed cross-asset and component-risk research

**No tested cross-asset mechanism establishes a new protected weekly/monthly direction or return-distribution winner.** Decaying temporary risk reduces the damage of a persistent HF-state substitution, but monthly RV CRPS0.022134 still trails unchanged Gaussian EGARCH0.021846. All history remains research-exposed; no model is promoted.

[Final conclusions](V28_FINAL_RESEARCH_CONCLUSIONS.md) · [Complete comparison across 10 leaderboards](V28_COMPLETE_MODEL_COMPARISON.md) · [Validation](V28_VALIDATION_AND_FALSIFICATION.md) · [Current operations](V28_OPERATIONAL_STATUS.md)

The12hypotheses and fixed verdict criteria were registered before new feature construction, fitting and scoring. The partial November26source harvest is preserved and referenced; this November30run contains newly executed experiments. The historical freeze stays November17, with later completed observations kept separately.

{links}

![Monthly component-risk comparison](figures/monthly-component-risk.png)

## Reproducible evidence

- [Protocol and fixed verdict rule](registration.json), [supplied mission](MISSION.md), [source/feature definitions](database/feature-definitions.csv), [as-of source joins](database/availability-casebook.csv.gz).
- [Preserved raw harvest](../../2026-11-26/run-001/database/acquisition-receipt.json), [all 98 source inventory entries](../../2026-11-26/run-001/database/source-inventory.csv), [30 primary series](database/primary-source-inventory.csv).
- [Complete endpoint casebook](endpoints/cases.csv.gz), [parent atoms/weights](endpoints/parent-laws.npz), [law reconstruction](endpoints/law-definition.json), [sign fitted states](endpoints/fitted-states.json), [location fitted states and exact-shift replay](endpoints/location-fitted-states.json).
- [Magnitude laws](magnitude/law-definition.json), [component risk laws](risk/rv-laws.npz), [full path recipes/hashes](risk/path-hashes.csv), [risk origin/decay states](risk/origin-states.csv).
- [Economic refit/reselection worlds](validation/economic-refit-nulls.csv), [conditional transient-state nulls](validation/risk-state-nulls.csv), [selection ranks](validation/reselection-ranks.csv), [fixed-rule verdicts](validation/fixed-rule-endpoint-verdicts.csv).
- [Cohorts/phases/month/block intervals](comparison/endpoint-intervals.csv), [risk intervals](comparison/risk-path-intervals.csv), [training-episode deletions](validation/training-episode-deletion-cases.csv.gz), [calibration bins](comparison/calibration-bins.csv).
- [Economic-event responses](events/response-cases.csv), [event fitted laws](events/fitted-states.json), [dated constituent active forecasts](constituents/date-cases.csv), [sector transmission](comparison/raw-and-sector-transmission.csv).
- [Independent checks of 20,244 law-score rows](verification/independent-numerics.json), [28 operational checks including the sealed V27 record](operations/verification.json), [predecessor integrity](verification/predecessor-integrity.csv).
- [Seven fresh completed cash sessions through November 27](post_freeze/receipt.json), excluded from all historical training/evaluation.
- [Source snapshot](code_snapshot/), [environment](environment-receipt.json), [final verification](verification-receipt.json), [SHA-256 manifest](manifest.json).

The matched historical populations remain265weekly(173earlier/92later) and217monthly(141/76), with53/11non-overlapping outcome windows. Event, constituent and lifetime analyses have separate denominators. There are no pre2025fitted states, targets beyondDecember2026, trades, capital deployment, new scheduler or backdated issues. V1–V27artifacts and the old V28data harvest are unchanged.

## Execution

From the repository, use `C:\\Python3\\python.exe -X utf8 -W ignore -m research.nifty_forecast_v28.<module>`. The executed order is `study_20261130`, `database_20261130`, `endpoint_20261130`, `magnitude_20261130`, `mechanisms_20261130`, `risk_20261130`, `risk_20261130 lifetimes`, `risk_nulls_20261130`, `auxiliary_20261130`, `validate_20261130 summary`, `validate_20261130 independent`, `validate_20261130 extra`, `validate_20261130 verdicts`, `postfreeze_20261130`, `reports_20261130`, then `seal_20261130`. Operations has its own read-only source/receipt. Set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and PYTHONDONTWRITEBYTECODE=1. Writers reject this sealed output; repeat in a separately versioned run rather than overwrite it.
'''
    readme=readme.replace('`validate_20261130 verdicts`,','`validate_20261130 auxiliary-intervals`, `validate_20261130 verdicts`, `archive_states_20261130`,')
    from .reports_20261130 import polish
    target('README.md').write_text(polish(readme),encoding='utf-8')
    index=ROOT/'NIFTY_V28_RESEARCH.md'
    index.write_text('''# NIFTY V28 — executed research

[Complete 17-report V28 record](artifacts/nifty_forecast_v28/2026-11-30/run-001/README.md)

[Final conclusions](artifacts/nifty_forecast_v28/2026-11-30/run-001/V28_FINAL_RESEARCH_CONCLUSIONS.md) · [Complete comparison](artifacts/nifty_forecast_v28/2026-11-30/run-001/V28_COMPLETE_MODEL_COMPARISON.md) · [Operations](artifacts/nifty_forecast_v28/2026-11-30/run-001/V28_OPERATIONAL_STATUS.md)

No newly validated winner or model promotion. V1–V27 and the prior V28 raw harvest remain unchanged. Twelve hypotheses and verdict criteria were registered before new experiments; complete laws, negative findings and independent checks are retained.
''',encoding='utf-8')
    bad=[];nlinks=0
    for p in [*OUT.glob('*.md'),index]:
        for raw in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            name=raw.strip('<>').split('#')[0]
            if not name or re.match(r'^[A-Za-z]+://',name):continue
            if name in ['manifest.json','verification-receipt.json']:continue
            nlinks+=1
            if not (p.parent/name).exists():bad.append(dict(file=p.name,target=name))
    assert not bad,bad
    checked=read('verification/independent-numerics.json')
    receipt=dict(sealed_at_utc=now(),required_reports=17,local_links_checked=nlinks,broken_links=bad,
        original_primary_populations=dict(weekly=265,monthly=217,nonoverlap_weekly=53,nonoverlap_monthly=11),
        original_artifact_code_index_entries_verified=len(old_checks),tracked_modified=git,
        independent_numerics=checked,operations_checks=op['checks_passed'],source_modules=len(files),
        registration_sha256=sha(OUT/'registration.json'),hypothesis_count=12,verdict_rule_written_before_scores=True,
        historical_freeze=FREEZE,maximum_authorized_target=LAST,independent_market_validation=False,no_model_promotion=True,orders=0)
    save('verification-receipt.json',receipt)
    entries=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(OUT.rglob('*')) if p.is_file() and p!=OUT/'manifest.json']
    manifest=dict(sealed_at_utc=now(),files=entries,related_files=[dict(path=index.relative_to(ROOT).as_posix(),bytes=index.stat().st_size,sha256=sha(index))],prior_source_bindings=reg['source_hashes'])
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    for x in entries:assert sha(OUT/x['path'])==x['sha256']
    print('V28 sealed:',len(entries),'files,17reports,',nlinks,'valid local links;',len(old_checks),'predecessor entries unchanged',flush=True)


if __name__=='__main__':main()
