# V24 reproduction

Use Python with numpy,pandas,scipy,scikit-learn,joblib,requests,matplotlib,lightgbm,pydantic-settings. This checkout was executed on Python3.14.4 with one BLAS/OMP thread. Exact installed versions are in environment.json. Run from the repository root. Complete data and all prior research remain in their original version folders.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
C:\Python3\python.exe -X utf8 -W ignore -m research.nifty_forecast_v24.verify --final
```

The verification command reads existing results, tests the contracts, rechecks predecessor custody and writes only V24 verification/manifest/code_snapshot outputs. It does not issue a forecast or place an order. Rebuilding reports is `python -m research.nifty_forecast_v24.report`.

The original experiment sequence was common→reproduce→experiment→path_calibration→evidence→falsification→state_archive→numerics. The main statistical writers reject completed result files so a new experiment does not overwrite this run; a real refit requires a separately registered V24 run/output root. The code snapshot, normalized-shape amendment and ten-case delayed-control warm-up amendment preserve the superseded implementations/results. Reports and evidence summaries may be deterministically reconstructed from saved laws and case tables without opening a new model search.

`pipeline replay` independently regenerates482 exact historical V14 laws. `native_current` reconstructs57 native columns, the held November phase law, neutral grids and exact weekly V14 core; `monthly_current` reconstructs the current monthly domestic/GJR core. New sources are GET-only, bounded after November 17 through completed November 25, written separately in V24. They are current retrievals and never historical09:10 receipts. Read-only authentication resolves the existing environment setting or ignored backend/.env; credentials are never included in artifacts.

`pipeline dry-run` records current ready and blocked nodes. The current acquisition helpers intentionally retain the November 26 decision/November 25 completed-close vintage; a later decision requires a separately dated preparation/output run rather than relabelling this snapshot. `pipeline issue --snapshot PATH` is an exclusive-write, time/clock/source/calendar/hash/freshness-gated transport for fully verified prepared laws; it is not a scheduler or a replacement for missing corporate/positioning/proxy builders. Never invoke it with a dry-run, fabricated timestamps or incomplete node receipts. No V24 issue was made.

Endpoint NPZ files contain concatenated arithmetic-return atoms and exact normalized weights with zero-based offsets; the case CSV supplies the law index. Saved path files contain cumulative log-relative OHLC, generator/method names, days and every 1024-path weight vector. Cast saved float32 support back to float64 for exactly the recorded path scoring. Null-case laws are lossless recipes: original benchmark parent index plus exact saved sign probability and the fixed zero-preserving I-projection. Their synthetic-world labels are not operational predictions.

[Research index](NIFTY_V24_RESEARCH.md)
