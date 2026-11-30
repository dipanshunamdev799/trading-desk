"""Pre-experiment registration of <=12 primary V27 hypotheses (written before any forecast is scored)."""
from .common import *

HYPOTHESES = {
    'H01': dict(name='HF measurement of current risk', claim='A log-HAR forecast built on the 5-minute subsampled total-QV proxy (overnight^2 + RV5ss + close-reconciliation^2) beats the same log-HAR built on daily squared close-to-close returns for the ORIGINAL future close-to-close RV target.', candidate='HAR_tqv5', control='HAR_dailysq'),
    'H02': dict(name='Overnight/intraday decomposition', claim='Separating overnight and regular-session components (component HAR, or two-equation component model) improves total close-to-close RV forecasts over the undivided HF total.', candidate='HAR_comp / COMP_two_equation', control='HAR_tqv5'),
    'H03': dict(name='HF HAR vs Gaussian EGARCH', claim='HAR_tqv5 beats the exposed V26 Gaussian-EGARCH risk law on original monthly RV metrics.', candidate='HAR_tqv5', control='Gaussian_EGARCH'),
    'H04': dict(name='Realized GARCH', claim='Log-linear Realized GARCH (daily return + tqv5 measurement equation), same monthly fit schedule, beats Gaussian EGARCH.', candidate='RealGARCH_tqv5', control='Gaussian_EGARCH'),
    'H05': dict(name='Realized EGARCH', claim='Realized EGARCH (asymmetric log-variance update with realized measurement innovation) beats Gaussian EGARCH.', candidate='RealEGARCH_tqv5', control='Gaussian_EGARCH'),
    'H06': dict(name='IV-anchored realized risk', claim='Adding prior-session ATM IV to HF HAR improves over HF HAR alone and over raw IV.', candidate='HAR_tqv5_IV', control='HAR_tqv5; raw_IV_Student6'),
    'H07': dict(name='Simple fixed mixture', claim='A 50/50 linear pool of Gaussian-EGARCH and HAR_tqv5 RV laws beats Gaussian EGARCH alone.', candidate='POOL_GaussEGARCH_HARtqv5', control='Gaussian_EGARCH'),
    'H08': dict(name='Downside semivariance', claim='Signed realized semivariances (and signed overnight gaps) add information beyond the total HF measure.', candidate='HAR_RS', control='HAR_tqv5'),
    'H09': dict(name='Continuous vs jump-sensitive variation', claim='Separating bipower (continuous) and RV-minus-BV (jump-sensitive) components, or a realized-quarticity measurement-error adjustment, improves HF HAR.', candidate='HAR_CJ; HAR_RQ', control='HAR_tqv5'),
    'H10': dict(name='Gaussian-EGARCH mechanism', claim='The Gaussian-EGARCH advantage comes from its estimated parameters/filtered state rather than its innovation law, under a centering-consistent fit x noise x state factorial.', candidate='factorial cells', control='Student6_EGARCH'),
    'H11': dict(name='Intraday volatility concentration', claim='(a) Prior-session concentration measures add to HF HAR at the native clock; (b) at a same-clock 10:15 post-open decision, first-hour variation improves the remaining-session RV forecast over a same-clock parent without it.', candidate='HAR_tqv5_conc; POST1015_firsthour', control='HAR_tqv5; POST1015_parent'),
    'H12': dict(name='Asymmetric risk and direction', claim='Asymmetric realized-risk features (semivariance imbalance, overnight/intraday imbalance, realized-vs-IV surprise, finance leadership x asymmetry) improve V23 weekly/monthly sign probabilities via chronological recalibration, or improve endpoint CRPS via sign-preserving asymmetric magnitude scaling, beyond bias-only, symmetric, delayed and shuffled controls.', candidate='DIR_asym*', control='V23 parents; bias/symmetric/delayed/shuffled'),
}

PROTOCOL = dict(
    clock='native 09:10 IST; prior-close daily + minute data; 08:55 snapshot fields of origin day only',
    target='Original protected future close-to-close RV sqrt(252/h sum r^2), h=5 (265 origins) and h=21 (217 origins), canonical V14 high-state cuts; auxiliary regular/overnight/tqv targets labelled separately and never compared with the original benchmark',
    primary_metrics='monthly RV CRPS and V26 variance QLIKE; secondary RV MAE, expand25 Brier; full distribution metrics reported',
    law_forms='primary: lognormal with df-inflated residual SD of the chronological training fit; alternatives (Phase 9): empirical residuals, moment-matched gamma',
    estimation='OLS on log annualized future mean variance; expanding window capped at 252 matured origins; Realized GARCH/EGARCH refit monthly on the identical V25 monthly training index sets used by V26 Gaussian EGARCH',
    uncertainty='circular block bootstrap of paired loss differences, blocks 21 and 42; cohorts early/later; h disjoint-window phases; leave-month-out; leave-top-decile-volatility-out',
    nulls='delayed (5-session lag) HF measures; block-shuffled HF-to-daily ratios preserving slow volatility level (39 seeds); randomized overnight/intraday splits preserving daily totals; refit-and-reselection null over the full HF HAR candidate family',
    selection_caveat='All 2025-2026 history is research-exposed through V1-V26; V27 corrections do not remove cumulative selection effects.',
)


def main():
    p = OUT / 'registration.json'
    if p.exists():
        raise RuntimeError('Registration is immutable once written')
    save('registration.json', dict(recorded_before_experiments_utc=now(), hypotheses=HYPOTHESES, protocol=PROTOCOL, count=len(HYPOTHESES)))
    print('Registered', len(HYPOTHESES), 'hypotheses')


if __name__ == '__main__':
    main()
