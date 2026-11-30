# NIFTY V34 — Consolidated daily, weekly and monthly references

Protected references remain separate objectives with original populations and clocks.

| objective | source | preserved_specification |
| --- | --- | --- |
| Daily opening | V16/V17 | Original08:55GIFT opening laws; V16n248,88.7097%,Brier0.100841452503; V17distinct0.100795recipe remains separate. |
| Daily direction | V33 | 0855full-day control n217,73.7327%,0.188501; no automatic replacement. |
| Regular-session direction | V33 | Price-only n217,52.5346%,Brier0.249407; neutral and exact target definition retained. |
| Daily RTHRV5 risk | V33 | HAR QLIKE0.178833on217; new daily memory/IV heads fail. |
| Total-QV risk | V27 | GIFT-informed QLIKE0.265910on265origins; distinct overnight/closing-inclusive target. |
| Weekly direction/endpoints | V23/V26 | Original joint endpoint/scenario recipes; previous17:00/preauction08:55/native09:10clocks remain distinct. |
| Weekly distributions/risk | V25/rawIV | Protected direct weekly return law and raw-IV risk/range/barrier references; no naive daily compounding. |
| Monthly direction/distributions | V23/V26 | Original21session endpoint/joint laws; V26direct return distribution retained. |
| Monthly risk | GaussianEGARCH / refreshedGaussian | Ordinarily refreshed future-risk and GaussianEGARCH target/clock/maturity definitions remain unchanged; no daily-to-monthly transfer selected from V34. |

| horizon | clock | n | brier | crps | max_error |
| --- | --- | --- | --- | --- | --- |
| 5 | previous_1700 | 263 | 0.239416 | 0.010698 | 6.93889e-18 |
| 5 | preauction_0855 | 265 | 0.238113 | 0.010309 | 1.38778e-17 |
| 5 | native_0910 | 265 | 0.218097 | 0.010116 | 9.88792e-17 |
| 21 | previous_1700 | 216 | 0.250000 | 0.025642 | 1.38778e-17 |
| 21 | preauction_0855 | 217 | 0.250000 | 0.025543 | 2.77556e-17 |
| 21 | native_0910 | 217 | 0.210496 | 0.022751 | 9.88792e-17 |

The V34 archive links/copies the sealed predecessor replay summaries, rather than pretending to refit all weekly/monthly models as a new discovery. No daily forecast is naively compounded to a weekly or monthly law. No new long-horizon candidate is selected.

[V16 opening replay](replay/V16-opening.csv) · [V17 opening replay](replay/V17-opening.csv) · [V27 risk replay](replay/V27-risk.csv) · [Weekly/monthly endpoint replay](replay/weekly-monthly-protected.csv) · [Source custody](audit/predecessor-after.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
