# V27 — High Frequency Risk Database

**The 466-session one-minute archive supports realized-risk measurement with negligible construction problems: 3 missing minutes in total, a flat volatility-signature curve and exact reconciliation of minute-derived returns to official daily returns (max error 3.3e-16).** The economically important discovery is that overnight gaps carry about as much close-to-close variance as the entire regular session.

## Construction

Per session: price grid P0 = open of the 09:15 bar, Pm = close of bar m (completed-bar timestamps); missing minutes carried forward and flagged (2025-03-25, 2025-04-04, 2025-04-23, one minute each). Special Muhurat sessions (2025-10-21, 2026-11-08: 60/70 bars) are measured over their own window and flagged; time-of-day blocks are undefined for them. Availability: a session's measures are complete at 15:30 IST and used only for origins on later sessions.

Daily log return decomposition, with nothing forced:

`r_daily = r_overnight + opening_auction + minute_session + final_discrepancy`, where opening_auction = log(official open / first-bar open), minute_session = log(P_last / P_0), final_discrepancy = log(official close / last-minute close).

- Opening auction term nonzero on 1 session (max 4.12 bp): the official open equals the first-bar open.
- Final discrepancy: mean -0.012 bp, SD 7.84 bp, max 49.4 bp, exactly zero on 74 sessions. It is kept as an explicit reconciliation term (its square enters the total-QV proxy), never absorbed.

## Variance budget (regular sessions, mean of daily squared return = 1)

| component | share |
|---|---:|
| overnight gap² | 0.5379 |
| regular-session RV (5-min subsampled) | 0.5587 |
| squared regular-session return | 0.5775 |
| cross term 2·r_on·r_regular | -0.1160 |
| final reconciliation² | 0.0085 |

The cross term is negative (overnight gaps partially reverse intraday; return correlation -0.104), so component shares do not add to one. The overnight share is tail-driven: by medians it is only 0.138, and the five largest gaps (2025-04-07, 2026-02-03, 2026-04-08, 2026-04-01, 2026-03-19) account for 39.5% of all overnight variance.

## Data-construction diagnostics

Mean first-order autocorrelation of one-minute returns is +0.0189 (slight positive: consistent with stale constituent updates in index construction, not bid-ask bounce); at five minutes -0.0180. Zero one-minute returns occur 0.96% of the time, so price discreteness is immaterial at this index level. Index OHLC contains no spread or signed order-flow information and none is inferred.

Files: [daily realized measures](database/daily-realized-measures.csv) · [minute variance profile](database/minute-variance-profile.csv) · [signature table](database/signature-and-estimator-comparison.csv) · [receipt with source hashes](database/receipt.json).
