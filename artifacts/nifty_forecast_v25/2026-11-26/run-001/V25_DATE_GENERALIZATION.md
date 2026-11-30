# V25 Date Generalization

The operator declares a decision date,09:10:00 IST timestamp, exact08:55 snapshot, previous completed NSE session and horizon. All dates and observations remain within2025–2026. Each source adapter writes only V25 artifacts. Expensive acquisition, input normalization, fitting and generation run in prepare; stage freezes complete laws, source/body hashes, actual receipt times, fitted-state maturity, code hashes and the official calendar certificate. The final issue command only validates and exclusively writes an immutable record during the real09:10–09:11:15 window. Late receipts retain their actual timestamps. Naming an old cutoff cannot authorize a backdated forecast.

```powershell
python -m research.nifty_forecast_v25.pipeline prepare --decision-date 2026-11-27
python -m research.nifty_forecast_v25.pipeline status --decision-date 2026-11-27
python -m research.nifty_forecast_v25.pipeline stage --decision-date 2026-11-27
python -m research.nifty_forecast_v25.pipeline issue --snapshot <concrete-snapshot-path>
python -m research.nifty_forecast_v25.pipeline replay
python -m research.nifty_forecast_v25.native_position replay
python -m research.nifty_forecast_v25.native_position shape-replay
python -m research.nifty_forecast_v25.native_position tail-replay
python -m research.nifty_forecast_v25.native_weekly
python -m research.nifty_forecast_v25.pipeline verify
python -m research.nifty_forecast_v25.pipeline ledger
```

November27 cannot be prepared using a partial November26 bar: the adapter rejects before the reference session's16:30 IST completed-observation guard, then requires that completed session's archives, complete bars and all model-specific exact dependencies. No scheduled issue or unattended automation was created. Status records separate computation verification from actual issue eligibility. The enum is VERIFIED, READY FOR VALID ISSUE, ISSUED, MISSED CUTOFF, BLOCKED BY DATA, BLOCKED BY REPLAY, BLOCKED BY CALENDAR. Missing foreign/GIFT nodes do not block independently verified domestic models.

Five independent post-freeze V14 generations were executed with each date's own reference, options lag, current feature row and strict matured label pool:

| decision | reference | phase_fold | weekly_target | monthly_target | new_completed_rows | weekly_p | monthly_p | latest_monthly_label |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-19 | 2026-11-18 | 2026-10-30 | 2026-11-26 | 2026-12-18 | 1 | 0.4781249999999999 | 0.43359375 | 2026-11-17 |
| 2026-11-20 | 2026-11-19 | 2026-10-30 | 2026-11-27 | 2026-12-21 | 2 | 0.4507812499999999 | 0.45703125 | 2026-11-18 |
| 2026-11-23 | 2026-11-20 | 2026-10-30 | 2026-11-30 | 2026-12-22 | 3 | 0.579296875 | 0.5 | 2026-11-19 |
| 2026-11-25 | 2026-11-23 | 2026-10-30 | 2026-12-01 | 2026-12-23 | 4 | 0.5478515625 | 0.501953125 | 2026-11-20 |
| 2026-11-26 | 2026-11-25 | 2026-10-30 | 2026-12-02 | 2026-12-24 | 5 | 0.5560546875000001 | 0.486328125 | 2026-11-23 |

The November24 holiday is excluded; November25 therefore references November23. The November8 Muhurat session is retained. January15 closure is applied only after its January12 announcement; February1 special opening is applied only after January16. The2026 annual calendar is not introduced before its stated December2025 publication. November26's five-session target ends December2; its21-session target ends December24. Targets extending into2027 fail closed rather than being truncated.

Historical and future readiness are deliberately distinct. Complete original482-case V14 replay uses archived dated V12/V13 input grids and original process risk; fresh forward preparation rebuilds native inputs and newly matured labels. The current monthly V14 location differs from V24's one-off dry-run because V24 stopped its monthly target library at the frozen historical table. V25 admits newly matured origins through reference October23 / target November23 when preparing November26, before the November25 reference boundary. Its current monthly domestic target location is approximately−0.00462024 versus the older frozen-library−0.0159611. The underlying formula,178-origin window and historical482-case replay remain intact. This is an expanded data-vintage reconstruction, never an amendment to the V24 archive.

Only the five core dates above and the full November26 downstream domestic chain have been executed against actual sources. The adapters and causal residual continuation are date-parameterized; this is not a claim that every future date has already been operationally replayed. New monthly GJR and stock-proxy fit boundaries must acquire and verify their own completed inputs, and unresolved international/GIFT branches remain explicit blockers. The specifically named V25 fixed-November control rejects December pending a separately registered monthly fit. Old unscored pre-freeze parents are reconstructed at their own folds; post-freeze weekly parents rebuild their own dated phase state. A post-freeze monthly old-parent reconstruction beyond the available dated GJR state is rejected rather than using today's fit.

Primary calendar sources: [NSE2026 annual circular](https://nsearchives.nseindia.com/content/circulars/CMTR71775.pdf), [January15 closure](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf), [February1 special session](https://nsearchives.nseindia.com/content/circulars/CMTR72349.pdf). The fetched annual PDF and receipt are retained under pipeline/sources/calendar/.
