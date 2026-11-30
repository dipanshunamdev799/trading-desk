# NIFTY V33 — Historical examples and forecast schema

Twelve historical replay examples demonstrate the output contract; no new operational forecast is issued.

[JSON schema](examples/forecast-schema.json) and [example receipt](examples/receipt.json) cover previous 18:15,08:55,10:20 and 15:00 at three 2026 historical dates each. Metadata contains issue timestamp, cutoff, reference price, per-source freshness and missing inputs. Opening law, both full/regular sign probabilities, unknown suffix sign, close/high/low quantiles, expected annualized RV5, range, variance, drawdown, fixed barriers and session behavior are generated from one joint law.

Explanation fields report past-known group contributions, agreement/disagreement and source availability. Standardized model contributions are not causal importance. Historical model-performance fields use only earlier replay dates, not the example's own future outcomes. Calibration limits and research-exposed status remain visible. Full first-touch order and unsupported dealer/intraday option information are absent by design.

[08:55example index](scenarios/index.csv) · [all historical JSON files](examples/) · [resolution sensitivity](audit/scenario-resolution.csv). The examples include only the frozen period ending November 17 and carryoperational_issue=false.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
