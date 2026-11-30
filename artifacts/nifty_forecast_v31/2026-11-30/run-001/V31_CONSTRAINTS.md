# NIFTY V31 — Mathematical constraint verification

## Executive Summary

The primary law changes probabilities on fixed joint paths while retaining registered parent moments exactly.

For statistic s=downside 21/(upside 21+downside 21)−0.5, form a residual t orthogonal to four joint sign-cell indicators and arithmetic returns at 5/21. The budget version also projects out annualized total variance at 5/21. Normalize max|t|=1, then w=(1+γt)/N with |γ|≤0.5. Thus weights remain positive, sum to 1 and preserve the constraints; singular redundant columns are handled by SVD, without relaxing targets. An infeasible or numerically failed direction falls back to the parent. Expected variance preservation does not preserve its entire distribution, nor require equal variance scenario by scenario.

Maximum sign-cell error **6.66 e-16**, arithmetic-mean error **4.21 e-17**, budget error **5.55 e-17**; projection fallbacks **0**. [All per-law checks](verification/constraints.csv.gz), [directions](verification/projection-directions.csv), [timing receipt](verification/timing-and-constraints.json).

[Research index](README.md).
