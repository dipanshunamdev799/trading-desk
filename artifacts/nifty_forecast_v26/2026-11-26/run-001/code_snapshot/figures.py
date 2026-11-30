import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .common import *
COLORS=['#334155','#059669','#7c3aed','#d97706','#dc2626','#0891b2']
def main():
    dest=OUT/'figures';dest.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16,'savefig.facecolor':'white'})
    p=pd.read_csv(OUT/'analysis/path-summary.csv');p=p[p.scope.eq('combined')&p.horizon.eq(21)].set_index('model')
    names=['V24_india_independent_days_v23_shape','unchanged_VAR','zero_location_joint_GJR','randomized_external_transition','symmetric_joint_return','fixed_intraday_excursion_scale']
    labels=['V24 sign-weighted candles','V25 fitted VAR','Zero location / joint residuals','Random state transitions','Symmetrized return shocks','Fixed excursion scale']
    fig,axes=plt.subplots(1,2,figsize=(13,5.4),layout='constrained')
    for ax,metric,title in zip(axes,['range_crps','normalized_range_crps'],['Arithmetic range CRPS','Scale-free log-range CRPS']):
        values=p.loc[names,metric];ax.scatter(values,np.arange(len(names)),c=COLORS,s=65,zorder=3);ax.set_yticks(np.arange(len(names)),labels);ax.invert_yaxis();ax.set_title(title);ax.set_xlabel('Lower is better')
    fig.suptitle('Monthly range attribution • 217 exposed origins; simple controls matter',fontsize=14);fig.savefig(dest/'range-mechanism.png',dpi=175);plt.close(fig)
    u=pd.read_csv(OUT/'uncertainty/parameter-spread-summary.csv');names=u.model.drop_duplicates().tolist()
    friendly={n:n.replace('_',' ').replace('V25 ','').replace('VAR ','VAR: ') for n in names}
    fig,axes=plt.subplots(1,2,figsize=(14,6.2),layout='constrained')
    for ax,h in zip(axes,[5,21]):
        g=u[u.horizon.eq(h)].set_index('model').reindex(names);values=100*g.positive_probability_sd
        ax.barh([friendly[n] for n in names],values,color=[COLORS[i%len(COLORS)] for i in range(len(names))]);ax.invert_yaxis();ax.set_xlim(0,23);ax.set_xlabel('Positive-probability parameter SD (percentage points)');ax.set_title('Weekly' if h==5 else 'Monthly')
        for j,v in enumerate(values):ax.text(v+.15,j,f'{v:.2f}',va='center',fontsize=9)
    fig.suptitle('Six representative origins • persistent daily location dominates probability spread',fontsize=14);fig.savefig(dest/'parameter-attribution.png',dpi=175);plt.close(fig)
    bounds=pd.read_csv(OUT/'analysis/path-family-intervals.csv.gz');fig,axes=plt.subplots(1,2,figsize=(13,6.1),layout='constrained')
    choices=['geometry_tilt','joint_joint','independent_scale_shape','independent_days']
    for ax,metric in zip(axes,['normalized_range_crps','efficiency_crps']):
        rows=[]
        for h in [5,21]:
            for name in choices:
                r=bounds[(bounds.horizon==h)&(bounds.reference=='volatility_joint')&(bounds.metric==metric)&(bounds.block==21)&(bounds.model==name)].iloc[0];rows.append((h,name,r))
        for j,(h,name,r) in enumerate(rows):
            ax.errorbar(r.gain,j,xerr=[[max(0,r.gain-r.simultaneous_lower)],[max(0,r.simultaneous_upper-r.gain)]],fmt='o',color=COLORS[0 if h==5 else 1],capsize=3)
        ax.set_yticks(np.arange(len(rows)),[f'{h} sessions: {n.replace("_"," ")}' for h,n,r in rows]);ax.invert_yaxis();ax.axvline(0,color='black',ls=':',lw=1);ax.set_xlabel('CRPS gain over volatility-only (positive is better)');ax.set_title(metric.replace('_crps','').replace('_',' ').title())
    fig.suptitle('Bounded-family 95% intervals • 21-origin blocks; exposed history',fontsize=14);fig.savefig(dest/'geometry-comparison.png',dpi=175);plt.close(fig)
    w=pd.read_csv(OUT/'falsification/world-statistics.csv');idcol='replicate' if 'replicate' in w else 'world'
    c1=next(c for c in w if c.startswith('selected_') and 'range' in c and 'normal' not in c and c.endswith('gain'))
    c2=next(c for c in w if c.startswith('selected_') and 'range' in c and 'normal' in c and c.endswith('gain'))
    fig,axes=plt.subplots(1,2,figsize=(12.4,4.8),layout='constrained')
    for ax,c,title in zip(axes,[c1,c2],['Range-CRPS gain','Normalized-range CRPS gain']):
        ax.hist(w.loc[w[idcol]>0,c],bins=12,color=COLORS[0],alpha=.85);value=float(w.loc[w[idcol]==0,c].iloc[0]);ax.axvline(value,color=COLORS[4],lw=2,label=f'Observed {value:.6f}');ax.axvline(0,color='black',ls=':',lw=1);ax.set_title(title);ax.set_xlabel('Past-only selected gain versus unconditional');ax.set_ylabel('Null worlds');ax.legend(frameon=False)
    fig.suptitle('39 refitted conditional worlds • not independent market histories',fontsize=14);fig.savefig(dest/'refit-null.png',dpi=175);plt.close(fig)
    save('figures/source-map.json',dict(recorded_at_utc=now(),figures={'range-mechanism.png':['analysis/path-summary.csv'],'parameter-attribution.png':['uncertainty/parameter-spread-summary.csv'],'geometry-comparison.png':['analysis/path-family-intervals.csv.gz'],'refit-null.png':['falsification/world-statistics.csv']},meaning='Descriptive research figures with exact source tables. Parameter diagnostics limitedtosixorigins;statisticalintervalsconditionalboundedfamilies,notcumulativeV1–V26adjustment.'))
    print('RenderedfourV26source-backedfigures.',flush=True)
if __name__=='__main__':main()
