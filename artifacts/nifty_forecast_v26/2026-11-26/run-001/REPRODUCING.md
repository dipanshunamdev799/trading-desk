# Reproducing the V26 research and operating the forecast runner

The two workflows are separate. Research replay cannot schedule,issue or settle a forecast. The Windows forecast task does not run research experiments. Historical fitting uses only2025–17 November2026 market observations; live completed observations and later genuine issue evidence reside outside the sealed research directory.

The statistical namespace is research/nifty_forecast_v26. A fresh replay uses the explicit `replay` wrapper,which refuses the sealed run,predecessors and forward_runtime. It binds output before stage imports,copies the original registration/mission and exact downloaded intraday calendar sources,and records stages/source hashes. Existing replay directories require `--resume`; fitting stages retain their overwrite guards. Reproduction is not a new preregistration or independent validation sample.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 -m research.nifty_forecast_v26.replay --output artifacts/nifty_forecast_v26/2026-11-26/replay-002 --stage database --stage forensics --stage ablations --stage uncertainty --stage generate --stage events --stage initial_recovery --stage stack --stage scheduled --stage transitions --stage transition_factorial --stage canonical_transitions --stage falsification --stage forensic_dates --stage forensic_labels --stage forensic_verify --stage transition_verify --stage reviewer --stage intraday_geometry --stage evidence --stage comparison --stage figures --stage reports
```

The full calculation is material work. Original exact endpoints,full-path supports or lossless recipes,fitted states,donor indices,parameter draws,source bodies and verification receipts are already retained. Importing a code_snapshot file in its archive location is not the supported replay route; restore modules to their recorded repository paths or use the real namespace. Numeric NPZ metadata is finalized to Unicode without changing any OHLC array. Recorded package versions and source hashes identify numerical-environment changes.

For safe rechecks of the completed substantive study, `python -m research.nifty_forecast_v26.reviewer` verifies chronology,geometry,full laws,selected joint paths and null score accounting; `python -m research.nifty_forecast_v26.transition_verify` checks the added volatility study. These verification routines write their own V26 receipts and do not fit new research candidates or call broker orders. The raw-case tables remain the controlling quantitative evidence.

For actual future forecasts,follow the separately verified [forecast-only instructions](V26_FORECAST_ONLY_RUNNER.md) and [operational verification](V26_OPERATIONAL_VERIFICATION.md). Only forecast_daemon sets the dedicated live output root artifacts/nifty_forecast_v26/forward_runtime. It requires a valid announced session,verified completed reference,actual cutoff/source freshness,causal fits,unchanged source/code/fit hashes and permitted2026 targets. No caller can turn a late dry-run into a genuine issue. The task's actual registered XML and hidden-launch guard probe are evidence of configuration,not a guarantee that the machine/network/user session will be available tomorrow.

All17 original issue records remain preserved with their original classifications;late diagnostics are not relabeled as native issues. November26 endpoint settlements require the original18:00 IST guard and verified completed outcomes. Live future logs,cache refreshes,issues and ledger changes are intentionally outside this sealed research manifest. The initial task runs settlement at18:05 IST26 November and morning preparation at08:15 IST27 November;it ends31 December2026,with per-horizon2027 target rejection.

Prior files are immutable dependencies. The V25 manifest and all its pinned sources/artifacts/related files are rechecked at package completion;Git's tracked predecessor diff must be empty. New V26 binary artifacts use V26-scoped Git LFS rules. Credentials are read from ignored local configuration,never copied into source snapshots or printed in receipts.
