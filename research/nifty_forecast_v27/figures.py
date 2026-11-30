"""V27 figures from saved tables only (no fitting)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from .common import *


def main():
    (OUT / 'figures').mkdir(parents=True, exist_ok=True)
    sig = pd.read_csv(OUT / 'database/signature-and-estimator-comparison.csv')
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    s = sig[sig.frequency_min.notna()]
    for sub, mk in [(False, 'o-'), (True, 's--')]:
        g = s[s.subsampled == sub].sort_values('frequency_min')
        ax[0].plot(g.frequency_min, g.mean_annualized_vol * 100, mk, label='subsampled (all offsets)' if sub else 'offset 0')
    ax[0].set_xscale('log'); ax[0].set_xticks([1, 2, 5, 10, 15, 30]); ax[0].set_xticklabels([1, 2, 5, 10, 15, 30])
    ax[0].set_xlabel('sampling interval (minutes)'); ax[0].set_ylabel('mean annualized regular-session vol (%)'); ax[0].set_title('Volatility signature: flat (little microstructure noise)'); ax[0].legend()
    prof = pd.read_csv(OUT / 'database/minute-variance-profile.csv')
    ax[1].plot(prof.bar, prof.share_of_mean_rv * 100)
    ax[1].set_xticks(list(range(0, 375, 60)) + [375]); ax[1].set_xticklabels(prof.clock.iloc[list(range(0, 375, 60))].tolist() + ['15:30'])
    ax[1].set_ylabel('% of mean daily one-minute RV'); ax[1].set_title('Intraday variance profile (464 regular sessions)'); ax[1].set_yscale('log')
    fig.tight_layout(); fig.savefig(OUT / 'figures/signature-and-profile.png', dpi=130); plt.close(fig)
    b = pd.read_csv(OUT / 'validation/risk-leaderboard.csv')
    for h in [21, 5]:
        g = b[b.horizon == h].sort_values('rv_crps').head(18)
        fig, ax = plt.subplots(figsize=(9, 6))
        ax.barh(g.model[::-1], g.rv_crps[::-1] * 100, color=['#c0392b' if m.startswith('Gaussian') else '#2c7fb8' if ('HAR' in m or 'Real' in m) else '#7f8c8d' for m in g.model[::-1]])
        ax.set_xlabel('mean RV CRPS (annualized vol points x100), lower is better'); ax.set_title(f'h={h}: original close-to-close RV target, {int(g.n.iloc[0])} origins')
        fig.tight_layout(); fig.savefig(OUT / f'figures/risk-leaderboard-h{h}.png', dpi=130); plt.close(fig)
    f = pd.read_csv(OUT / 'forensics/factorial-cases.csv.gz')
    g = f[f.horizon == 21].groupby('model')[['rv_crps', 'rv_cover80']].mean().sort_values('rv_crps')
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(g.index[::-1], g.rv_crps[::-1] * 100, color='#2c7fb8')
    for k, (crps, cov) in enumerate(zip(g.rv_crps[::-1], g.rv_cover80[::-1])):
        ax.text(crps * 100 + .02, k, f'80% cover {cov:.2f}', va='center', fontsize=8)
    ax.set_xlabel('monthly RV CRPS x100'); ax.set_title('Centering-consistent EGARCH factorial (h=21, 217 origins)')
    fig.tight_layout(); fig.savefig(OUT / 'figures/egarch-factorial.png', dpi=130); plt.close(fig)
    print('figures written')


if __name__ == '__main__':
    main()
