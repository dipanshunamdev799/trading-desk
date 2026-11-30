"""Seal the separate V27 follow-up after both statistical and operational lanes finish."""
from pathlib import Path
import importlib.metadata
import json
import platform
import re
import shutil
import sys
from .review_20261130 import ROOT, OLD, OUT, AUDIT, sha, stamp


def main():
    if (OUT/'manifest.json').exists():
        raise RuntimeError('Preserve this sealed review; do not reseal in place')
    required=['OPERATIONAL_STATUS','FORWARD_RESEARCH_LEDGER','REPRODUCTION_AND_BENCHMARKS',
              'HIGH_FREQUENCY_RISK_DATABASE','REALIZED_VOLATILITY_MEASUREMENT',
              'OVERNIGHT_AND_INTRADAY_RISK_DECOMPOSITION','INTRADAY_VOLATILITY_CONCENTRATION',
              'CONTINUOUS_AND_JUMP_SENSITIVE_RISK','HIGH_FREQUENCY_VOLATILITY_MODELS',
              'GAUSSIAN_EGARCH_FORENSICS','REALIZED_RISK_DISTRIBUTIONS',
              'ASYMMETRIC_RISK_AND_DIRECTIONAL_INTELLIGENCE','HIGH_FREQUENCY_INFORMED_MARKET_PATHS',
              'VALIDATION_AND_FALSIFICATION','COMPLETE_MODEL_COMPARISON','FINAL_RESEARCH_CONCLUSIONS','NEXT_EXPERIMENTS']
    selected={}
    for name in required:
        p=OUT/f'V27_{name}.md'
        if not p.exists():p=OLD/f'V27_{name}.md'
        assert p.is_file(),name
        selected[name]=dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p))
    for name in ('OPERATIONAL_STATUS','FORWARD_RESEARCH_LEDGER'):
        assert selected[name]['file'].startswith(OUT.relative_to(ROOT).as_posix()),name+' must be current'
    intent=json.loads((AUDIT/'review-intent.json').read_text())
    assert sha(OLD/'manifest.json')==intent['original_manifest_sha256']
    proof=json.loads((AUDIT/'predecessor-final-integrity.json').read_text())
    assert not proof['failures'] and not proof['tracked_modified']
    op=json.loads((OUT/'operations_review/repair-verification.json').read_text())
    assert op['failed']==0 and op['passed']>=16
    binding=json.loads((OUT/'operations_review/task-action-update.json').read_text())
    assert binding['ActionOnlyChanged'] and binding['NewSchedulersCreated']==0 and not binding['TaskStartedManually']
    assert all(binding[k] for k in ['TriggersByteEquivalent','SettingsByteEquivalent','PrincipalsByteEquivalent'])
    assert binding['WrapperSha256']==sha(ROOT/'research/nifty_forecast_v27/operational_review_20261130.py')
    assert binding['WrapperSha256']==op['source']['sha256']
    snap=OUT/'code_snapshot';snap.mkdir(exist_ok=True)
    for p in sorted((ROOT/'research/nifty_forecast_v27').glob('*.py')):
        shutil.copy2(p,snap/p.name)
    env=dict(recorded_at_utc=stamp(),python=sys.version,platform=platform.platform(),
             packages={k:importlib.metadata.version(k) for k in ['numpy','pandas','scipy','scikit-learn','joblib']})
    (OUT/'environment-receipt.json').write_text(json.dumps(env,indent=2),encoding='utf-8')
    broken=[];links=0
    for p in OUT.glob('*.md'):
        for raw in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            dest=raw.strip('<>').split('#')[0]
            if not dest or re.match(r'^[a-zA-Z]+://',dest):continue
            if dest=='manifest.json':continue  # Written after the final verification receipt.
            target=p.parent/dest
            links+=1
            if not target.exists():broken.append(dict(file=p.name,target=dest))
    assert not broken,broken
    receipt=dict(sealed_at_utc=stamp(),scope='November30 follow-up to existing November26 V27 study',
        required_report_count=len(selected),required_reports=selected,local_links_checked=links,broken_links=broken,
        statistical_completion=json.loads((AUDIT/'completion.json').read_text()),
        expanded_predecessor_integrity=proof,operational_checks=op['passed'],
        task_action_only_changed=True,new_schedulers=0,original_study_overwritten=False,
        no_model_promotion=True,independent_market_validation=False,orders=0)
    (OUT/'verification-receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    files=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p))
           for p in sorted(OUT.rglob('*')) if p.is_file() and p!=OUT/'manifest.json']
    index=ROOT/'NIFTY_V27_REVIEW_2026-11-30.md'
    manifest=dict(sealed_at_utc=stamp(),files=files,
        related_files=[dict(path=index.relative_to(ROOT).as_posix(),bytes=index.stat().st_size,sha256=sha(index))],
        old_run_manifest_sha256=sha(OLD/'manifest.json'),
        source_command='python -X utf8 -W ignore -m research.nifty_forecast_v27.seal_review_20261130')
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    for x in files:assert sha(OUT/x['path'])==x['sha256']
    print('Sealed follow-up:',len(files),'files;',len(selected),'required reports linked;',links,'local links verified',flush=True)


if __name__=='__main__':
    main()
