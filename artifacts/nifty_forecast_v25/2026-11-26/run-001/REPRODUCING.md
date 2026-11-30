# Reproducing V25

Run commands from the repository root with the recorded Python environment. All V1–V24 source/data files are read-only dependencies. `models/preparation.joblib` and `models/fitted-states.json.gz` retain each chronological state; every endpoint law retains exact atoms/weights. Full OHLC laws are saved directly or reconstructible from retained recipes and their full-support hashes. All historical observations remain research-exposed.

Safe verification of the sealed run:

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 -m research.nifty_forecast_v25.reviewer
python -X utf8 -m research.nifty_forecast_v25.verify
```

Fitting/generation modules reject accidental overwrite. For an isolated reproduction choose a separate new output and execute stages in dependency order; `--resume` must be explicit for an existing replay. The wrapper copies the original registration and mission, preserving their provenance rather than pretending this is a newly preregistered study. It sets the V25 output root before importing any stage and refuses the sealed run or a predecessor directory.

```powershell
python -X utf8 -m research.nifty_forecast_v25.replay --output artifacts/nifty_forecast_v25/2026-11-26/replay-002 --stage reproduce --stage synthetic --stage database --stage models --stage generate --stage diagnostics --stage precision --stage evidence --stage gap_controls --stage contributions --stage risk_references --stage secondary_controls --stage supplemental_evidence --stage falsification --stage figures --stage report
```

`reproduce` also runs prior forensics. Research stages have no broker/order calls. The isolated database-stage smoke test rebuilt all466 rows identically and verified sealed-output rejection/source invariance. The full historical computation is material work; its original complete outputs and checks are already retained. Changed library versions may change numerical fitted states; source/environment receipts let a reviewer identify that difference. Generated figures are static scientific comparisons, with their source CSV map and visual QA recorded.

Native engineering runs separately. See reports14–17 for explicit prepare/stage/issue CLI arguments, source-refresh receipts, calendar and exact cutoff gates. Replaying research does not issue a forecast. The native writer checks the actual clock internally and rejects late issuance; the November26 outputs are missed-cutoff dry-runs. Next-date preparation requires that date's verified completed reference and model-specific dependencies. The full weekly V23 worst-environment17-field correction retains its separate replay blocker.

First-pass statistical code/results and null worlds are retained under engineering-amendments/recursive-first-pass and falsification-first-pass, with the failed corrected-null adapter preflight separate. Those are withdrawn, not eligible alternate winners. The secondary H07 JSON serialization failure preserves its initial valid law arrays and registration; mapping missing feature metadata to JSON null leaves every law array identical. All corrections and late controls are explicit.

The20 requested reports and12 primary leaderboards are linked from README.md. Binary artifacts are scoped to Git LFS by the new V25-only .gitattributes. Credentials remain in ignored local configuration and are excluded from code snapshots and manifests. No recurring automation or orders were created.
