"""Code snapshot, staged research-only candidate spec, README, root index and SHA-256 manifest."""
import shutil, sys, platform
from .common import *


def stage_candidate():
    fx = pd.read_csv(OUT / 'forensics/exact-copy-hash-checks.csv')
    pr = read('paths/receipt.json')
    spec = dict(candidate_id='V27_STAGED_Gaussian_EGARCH_risk_v1', status='STAGED RESEARCH-ONLY CANDIDATE - not issued, not wired into Codex_NIFTY_V26_Forecast_Only_2026, not part of the verified prospective panel',
                definition=dict(fit='Gaussian quasi-likelihood EGARCH(1,1) on percent daily close-to-close log returns: lv_{t+1}=(1-b)mu+b lv_t+a(|z_t|-sqrt(2/pi))+lam z_t; bounds mu[-4,3], b[.12,.987], a[.012,.55], lam[-.38,.24]; L-BFGS-B 40 iterations; first 12 observations excluded from the objective',
                                training='Exactly the V25 monthly training index set for the origin month (expanding to 252 sessions); refit monthly',
                                state='Filtered from the first training index through the previous completed session',
                                simulation='V25 zero-location simulator, 1024 standard-normal innovations from common_random(i), recursion centre 0.75 with mu_sim = mu + a(0.75 - sqrt(2/pi))/(1 - b) (centering-consistent for Gaussian noise), historical candle excursions',
                                outputs='Complete future RV law, expansion/contraction/high-state event probabilities, joint OHLC paths for 5 and 21 sessions'),
                reproduction=dict(v26_path_hash_matches_in_V27_factorial=int(fx[fx.cell.eq('F01')].match.sum()), origins=int(fx[fx.cell.eq('F01')].shape[0]),
                                  v26_path_hash_matches_in_V27_paths=pr['v26_path_hash_matches'], path_hash_checks=pr['v26_path_hash_checks'],
                                  monthly_metrics_reproduced='RV MAE 0.032533, CRPS 0.021846, QLIKE 0.170057, expand25 Brier 0.151577 recomputed independently from exact laws'),
                references_unchanged=['GJR (protected V13 point)', 'Student-t EGARCH (protected V14 point)', 'V26 Student6_EGARCH / Student6_GJR path laws'],
                promotion_rule='Requires explicit authorization to add to the runner, then genuine prospective issues scored after their own 18:00 IST guards. Retrospective exposed scores alone never promote it.',
                orders=0)
    save('operations/staged-gaussian-egarch-candidate.json', spec)


def main():
    stage_candidate()
    snap = OUT / 'code_snapshot'
    snap.mkdir(exist_ok=True)
    for p in sorted(SRC.glob('*.py')):
        shutil.copy2(p, snap / p.name)
    import numpy, pandas, scipy
    save('environment-receipt.json', dict(recorded_at_utc=now(), python=sys.version, platform=platform.platform(), numpy=numpy.__version__, pandas=pandas.__version__, scipy=scipy.__version__))
    links = '\n'.join(f'{k + 1}. [V27 — {n.replace("_", " ").title()}](V27_{n}.md)' for k, n in enumerate(REPORTS))
    readme = f"""# NIFTY V27 — high-frequency realized-risk research

**Better measurement of today's intraday risk did not produce better forecasts of the protected future close-to-close volatility.** On the original monthly target, every high-frequency HAR and Realized GARCH/EGARCH candidate trails the exposed V26 Gaussian EGARCH. The useful new information is narrower: pre-open GIFT gap information for the next session's overnight variance, and first-hour variation for the same session's remaining variance. Retrospective evidence remains separate from genuine operational issuance.

{links}

[Registration (12 hypotheses, written before experiments)](registration.json) · [Realized-measure database](database/daily-realized-measures.csv) · [Risk leaderboard](validation/risk-leaderboard.csv) · [Paired intervals](validation/risk-paired-intervals.csv) · [Placebo ranks](validation/placebo-ranks.csv) · [Operational status](operations/status.json) · [Staged candidate spec](operations/staged-gaussian-egarch-candidate.json)

![Volatility signature and intraday profile](figures/signature-and-profile.png)

![Monthly risk leaderboard](figures/risk-leaderboard-h21.png)

![EGARCH factorial](figures/egarch-factorial.png)

[Code snapshot](code_snapshot/) · [SHA-256 manifest](manifest.json) · Data: 2025-01-01 to 2026-11-17 only; no pre-2025 data, no 2027 target, no orders.
"""
    (OUT / 'README.md').write_text(readme, encoding='utf-8')
    (ROOT / 'NIFTY_V27_RESEARCH.md').write_text(f"""# NIFTY V27 — executed research

[Complete 17-report V27 record](artifacts/nifty_forecast_v27/2026-11-26/run-001/README.md)

[Final conclusions](artifacts/nifty_forecast_v27/2026-11-26/run-001/V27_FINAL_RESEARCH_CONCLUSIONS.md) · [Operational status](artifacts/nifty_forecast_v27/2026-11-26/run-001/V27_OPERATIONAL_STATUS.md) · [Full comparison](artifacts/nifty_forecast_v27/2026-11-26/run-001/V27_COMPLETE_MODEL_COMPARISON.md)

All V1–V26 artifacts remain unchanged. Research-exposed history; no validated new champion.
""", encoding='utf-8')
    files = sorted(p for p in OUT.rglob('*') if p.is_file() and p.name != 'manifest.json')
    save('manifest.json', dict(recorded_at_utc=now(), files=[dict(path=p.relative_to(OUT).as_posix(), bytes=p.stat().st_size, sha256=sha(p)) for p in files]))
    print('manifest', len(files), 'files')


if __name__ == '__main__':
    main()
