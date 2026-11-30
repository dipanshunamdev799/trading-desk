"""Static source-backed scientific figures; every plotted row remains in CSV."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .common import *

COLORS=['#334155','#059669','#7c3aed','#d97706','#dc2626']
FOCUS=['zero_gjr_student','ridge_gjr_student','ridge_decay5_gjr','gas_location_scale','state_fitted_var_gjr']
LABELS=['Zero drift GJR','Daily Ridge + GJR','Five-session decay','Joint GAS','Fitted state VAR']

def main():
    dest=OUT/'figures';dest.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16,'figure.facecolor':'white','savefig.facecolor':'white'})
    d=pd.read_csv(OUT/'analysis/daily-comparison.csv');d=d[d.scope.eq('combined')].set_index('model')
    comp=pd.read_csv(OUT/'analysis/component-comparison.csv')
    fig,axes=plt.subplots(1,2,figsize=(12.8,5.2),layout='constrained')
    names=['zero_gjr_student','daily_structural_gaussian','daily_ar_gaussian','innovation_regression_gaussian','gas_joint'];labels=['Zero drift GJR','Structural location','Daily AR','Innovation regression','Joint GAS']
    axes[0].scatter(d.loc[names,'brier'],np.arange(len(names)),c=COLORS,s=70,zorder=3);axes[0].set_yticks(np.arange(len(names)),labels);axes[0].axvline(.25,color='black',ls='--',lw=1);axes[0].set_xlim(.245,.26);axes[0].invert_yaxis();axes[0].set_xlabel('Directional Brier (lower is better)');axes[0].set_title('Daily direction: 390 exposed outcomes')
    targets=['overnight','regular_session','remaining_after_0920'];x=np.arange(3)
    for j,model in enumerate(['zero_location','regularized_location']):
        g=comp[comp.model.eq(model)].set_index('target_type');axes[1].bar(x+(j-.5)*.35,g.loc[targets,'brier'],width=.35,color=COLORS[j],label=['Zero location','Regularized location'][j])
    axes[1].set_xticks(x,['Opening gap','Regular session','After 09:20']);axes[1].set_ylim(0,.29);axes[1].set_ylabel('Directional Brier');axes[1].legend(frameon=False);axes[1].set_title('Opening-gap information is a separate target')
    fig.suptitle('NIFTY V25 • Daily direction versus session attribution',fontsize=15);fig.savefig(dest/'daily-and-gap-attribution.png',dpi=175);plt.close(fig)
    q=pd.read_csv(OUT/'analysis/original-horizon-comparison.csv');q=q[q.scope.eq('combined')]
    sets={5:['V23_direction','V24_distribution','direct75_state_fitted_var_gjr25','zero_gjr_student','ridge_gjr_student','gas_location_scale'],21:['V23_sign','V24_rolling','direct75_gas_location_scale25','zero_gjr_student','state_persistence_gjr','gas_location_scale']}
    display={5:['V23 direction','V24 shape','75/25 direct–VAR','Zero drift GJR','Daily Ridge GJR','Joint GAS'],21:['V23 sign','V24 rolling shape','75/25 direct–GAS','Zero drift GJR','Held external state','Joint GAS']}
    fig,axes=plt.subplots(2,2,figsize=(13.5,8),layout='constrained')
    for row,h in enumerate([5,21]):
        g=q[q.horizon.eq(h)].set_index('model').loc[sets[h]]
        for col,metric in enumerate(['brier','crps']):
            ax=axes[row,col];values=g[metric].to_numpy()*(10000 if metric=='crps' else 1)
            ax.scatter(values,np.arange(len(values)),c=['#059669','#059669','#7c3aed','#64748b','#64748b','#64748b'],s=65,zorder=3);ax.set_yticks(np.arange(len(values)),display[h]);ax.invert_yaxis();ax.set_xlim(min(values)*.94,max(values)*1.03)
            ax.set_title(f'{"Weekly (265 origins; 53 disjoint)" if h==5 else "Monthly (217 origins; 11 disjoint)"} • {metric.upper()}')
            ax.set_xlabel('CRPS in return basis points' if metric=='crps' else 'Brier')
            for i,v in enumerate(values):ax.text(v+max(values)*.003,i,f'{v:.2f}' if metric=='crps' else f'{v:.4f}',va='center',fontsize=9)
    fig.suptitle('Exposed point estimates • smaller is better; differences are not validated superiority',fontsize=14);fig.savefig(dest/'direct-versus-daily.png',dpi=175);plt.close(fig)
    p=pd.read_csv(OUT/'analysis/joint-prefix-comparison.csv');g=p[p.model.isin(FOCUS)]
    fig,axes=plt.subplots(1,2,figsize=(12.5,5),layout='constrained')
    for name,label,color in zip(FOCUS,LABELS,COLORS):
        z=g[g.model.eq(name)].groupby('horizon').apply(lambda x:pd.Series({k:np.average(x[k],weights=x.n) for k in ['width80','brier']}),include_groups=False)
        for ax,metric in zip(axes,['width80','brier']):ax.plot(z.index,z[metric]*(100 if metric=='width80' else 1),marker='o',label=label,color=color)
    axes[0].set_ylabel('80% return interval width (percentage points)');axes[1].set_ylabel('Directional Brier');axes[1].axhline(.25,color='black',ls=':',lw=1)
    for ax in axes:ax.set_xlabel('Sessions from original issue');ax.set_xticks([1,3,5,10,15,21])
    axes[0].legend(frameon=False,fontsize=9);fig.suptitle('One coherent path law • 217 common monthly origins; no observed future updates',fontsize=14);fig.savefig(dest/'horizon-decay-and-uncertainty.png',dpi=175);plt.close(fig)
    s=pd.read_csv(OUT/'synthetic/summary.csv',keep_default_na=False);s=s[s.horizon.eq(21)]
    env=s.environment.drop_duplicates().tolist();fig,ax=plt.subplots(figsize=(12,5),layout='constrained');x=np.arange(len(env))
    for j,(name,label,color) in enumerate([('zero_drift','Zero drift',COLORS[0]),('direct_horizon','Direct horizon',COLORS[1]),('iterated_fitted','Daily fitted iteration',COLORS[2])]):
        z=s[s.model.eq(name)].set_index('environment').reindex(env);ax.bar(x+(j-1)*.24,z.brier,width=.24,label=label,color=color)
    ax.set_xticks(x,[v.replace('_','\n') for v in env]);ax.set_ylim(0,float(s.brier.max())*1.18);ax.set_ylabel('21-session directional Brier');ax.legend(frameon=False,ncol=3);ax.set_title('Synthetic mechanisms • 12 seeds per environment; separate from NIFTY evidence',fontsize=14)
    fig.savefig(dest/'synthetic-mechanisms.png',dpi=175);plt.close(fig)
    save('figures/source-map.json',dict(recorded_at_utc=now(),figures={'daily-and-gap-attribution.png':['analysis/daily-comparison.csv','analysis/component-comparison.csv'],'direct-versus-daily.png':['analysis/original-horizon-comparison.csv'],'horizon-decay-and-uncertainty.png':['analysis/joint-prefix-comparison.csv'],'synthetic-mechanisms.png':['synthetic/summary.csv']},interpretation='Static descriptive scientific figures; no iid error bars, no independent validation claim, no new model selection. Every source row remains inspectable.'))
    print('Rendered4source-backed scientific figures.',flush=True)

if __name__=='__main__':main()
