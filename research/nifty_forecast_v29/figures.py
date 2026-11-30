"""Exportable scientific figures from saved reviewed score tables."""
from .common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

COLORS=['#0072B2','#D55E00','#009E73','#CC79A7','#666666']
def finish(fig,name):
    fig.tight_layout();fig.savefig(target('figures/'+name),dpi=170,bbox_inches='tight');plt.close(fig)
def main():
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','savefig.facecolor':'white'})
    clocks=['preauction_0855',*LATE];labels=['08:55','09:25','10:20','12:30','15:00']
    e=read_csv(OUT/'comparison/endpoint-metrics.csv');e=e[e.scope.eq('matched_five')&e.cohort.eq('combined')]
    fig,axs=plt.subplots(1,2,figsize=(11,4))
    for ax,h in zip(axs,[5,21]):
        for j,name in enumerate(['no_update','clock_update','price_only','native_reference']):
            z=e[e.horizon.eq(h)&e.model.eq(name)].set_index('clock').reindex(clocks);ax.plot(range(5),z.brier,marker=['o','s','^','D'][j],color=COLORS[j],label=name.replace('_',' '))
        ax.set_xticks(range(5),labels);ax.set_title(f'{h} sessions: same endpoint and up event');ax.set_ylabel('Brier score (lower is better)');ax.grid(axis='y',alpha=.2)
    axs[1].legend(fontsize=8);fig.suptitle('Later price information does not establish a directional winner',fontsize=13)
    finish(fig,'clock-direction.png')
    r=read_csv(OUT/'risk/cases.csv.gz');fig,axs=plt.subplots(1,2,figsize=(11,4))
    for ax,h in zip(axs,[5,21]):
        matched=set.intersection(*[set(r[r.horizon.eq(h)&r.clock.eq(c)&r.model.eq('Gaussian_no_update')].day) for c in clocks]);rr=r[r.day.isin(matched)]
        for j,name in enumerate(['Gaussian_no_update','prefix_bridge']):
            z=rr[rr.horizon.eq(h)&rr.model.eq(name)].groupby('clock').rv_crps.mean().reindex(clocks);ax.plot(range(5),z,marker=['o','s'][j],color=COLORS[j],label=name.replace('_',' '))
        ax.set_xticks(range(5),labels);ax.set_title(f'{h} sessions');ax.set_ylabel('Annualized RV CRPS (lower is better)');ax.grid(axis='y',alpha=.2)
    axs[0].legend(fontsize=8);fig.suptitle('Observing today improves a fixed weekly risk target',fontsize=13)
    finish(fig,'clock-risk.png')
    s=read_csv(OUT/'comparison/selective-metrics.csv');s=s[s.cohort.eq('combined')&s.criterion.eq('conditional_error')]
    fig,axs=plt.subplots(1,2,figsize=(11,4))
    for ax,h in zip(axs,[5,21]):
        for j,clock in enumerate(clocks):
            z=s[s.horizon.eq(h)&s.clock.eq(clock)].sort_values('nominal_coverage');ax.plot(z.actual_coverage,z.brier,marker=['o','s','^','D','v'][j],color=COLORS[j],label=labels[j])
        ax.set_title(f'{h} sessions');ax.set_xlabel('Actual fraction retained (warm-up included)');ax.set_ylabel('Retained Brier score');ax.grid(alpha=.2)
    axs[1].legend(fontsize=8);fig.suptitle('Predicted reliability does not deliver a dependable risk–coverage curve',fontsize=13)
    finish(fig,'selective-quality.png')
    l=read_csv(OUT/'comparison/lifetime-matched-cohort-metrics.csv');l=l[l.clock.eq('1020')&l.kind.eq('excluding_first')];base=l[l.signal.eq('baseline')].set_index('horizon')
    fig,axs=plt.subplots(1,2,figsize=(11,4))
    for j,name in enumerate(['gap','GIFT','trend','prefix_risk','IV']):
        z=l[l.signal.eq(name)].set_index('horizon').reindex([2,3,5,10,15,21]);b=base.reindex(z.index)
        axs[0].plot(z.index,b.brier-z.brier,marker=['o','s','^','D','v'][j],color=COLORS[j],label=name)
        axs[1].plot(z.index,b.qlike-z.qlike,marker=['o','s','^','D','v'][j],color=COLORS[j],label=name)
    for ax,title in zip(axs,['Direction: Brier gain','Risk: mean-variance QLIKE gain']):
        ax.axhline(0,color='black',lw=.7);ax.set_xlabel('Endpoint horizon, excluding first session');ax.set_ylabel(title);ax.set_xticks([2,3,5,10,15,21]);ax.grid(alpha=.2)
    axs[1].legend(fontsize=8);fig.suptitle('Information lifetime is source-dependent and unstable (auxiliary)',fontsize=13)
    finish(fig,'information-lifetimes.png')
    print('Four scientific figures saved',flush=True)

if __name__=='__main__':main()
