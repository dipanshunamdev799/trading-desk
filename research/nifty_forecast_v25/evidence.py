"""Original-population comparisons and bounded dependence-aware uncertainty."""
from scipy.optimize import minimize
from scipy.special import expit,logit
from .common import *
from .laws import load,piece
from research.nifty_forecast_v24.calibration import auc
from research.nifty_forecast_v24.evidence import block_intervals

LOSSES=['brier','crps','log_loss','mae','interval80','tail_down_brier','tail_up_brier','magnitude_mae']

def disjoint(g):
    last='';ids=[]
    for r in g.sort_values('day').itertuples():
        if r.day>last:ids.append(r.Index);last=r.target
    return g.loc[ids]

def summary(g):
    p=g.p.to_numpy(float);y=g.actual.gt(0).to_numpy();pred=p>=.5
    design=np.c_[np.ones(len(p)),logit(p.clip(EPS,1-EPS))]
    def objective(b):
        eta=design@b;prob=expit(eta)
        return float(np.mean(np.logaddexp(0,eta)-y*eta)+.0001*(b@b)),design.T@(prob-y)/len(y)+.0002*b
    result=minimize(objective,[0.,1.],jac=True,method='BFGS')
    out=dict(n=len(g),disjoint_n=len(disjoint(g)) if 'target' in g else len(g),probability=float(p.mean()),positive_rate=float(y.mean()),
        accuracy=float(np.mean(pred==y)),balanced_accuracy=float(np.mean([np.mean(pred[y==k]==k) for k in [False,True] if (y==k).any()])),auc=auc(p,y),
        diagnostic_intercept=float(result.x[0]),diagnostic_slope=float(result.x[1]),rmse=float(np.sqrt(g.squared_error.mean())),coverage80=float(g.cover80.mean()),width80=float(g.width80.mean()))
    out.update({k:float(g[k].mean()) for k in LOSSES if k in g})
    if 'negative_log_density' in g:out['negative_log_density']=float(g.negative_log_density.mean())
    return out

def endpoint():
    new=pd.read_csv(OUT/'primary/cases.csv.gz');bench=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz')
    neutral=pd.read_csv(OUT/'reproduction/neutral-earlier-clock-cases.csv.gz');neutral['source_clock']=neutral.clock;neutral['clock']='native_0910';neutral['model']='neutral_0855_carried_forward'
    f=pd.concat([new,bench,neutral],ignore_index=True);rows=[];bounds=[];stability=[];position={d:i for i,d in enumerate(pd.read_csv(OUT/'database/daily-observations.csv').day)}
    for (h,name),g in f.groupby(['horizon','model']):
        for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')]),('original_disjoint',disjoint(g))]:
            rows.append(dict(horizon=h,model=name,scope=scope,clock='native_0910',source_clock='preauction_0855' if name.startswith('neutral_') else 'native_0910',**summary(t)))
    for h,g in f.groupby('horizon'):
        refs=['V23_direction','V23_distribution','V24_distribution','zero_gjr_student'] if h==5 else ['V21_position','V23_sign','V24_rolling','zero_gjr_student']
        names=list(new[new.horizon.eq(h)].model.unique());dates=sorted(g.day.unique())
        for metric in LOSSES:
            mat=g.pivot(index='day',columns='model',values=metric).reindex(dates)
            for reference in refs:
                keep=[k for k in names if k!=reference];delta=mat[reference].to_numpy()[:,None]-mat[keep].to_numpy()
                for b in [21,42]:
                    x=block_intervals(delta,b,SEED+h+b);x['horizon']=h;x['reference']=reference;x['metric']=metric;x['model']=keep;bounds.append(x)
                if metric not in ['brier','crps'] or reference=='zero_gjr_student':continue
                for j,name in enumerate(keep):
                    diff=delta[:,j];months=np.array(dates,dtype='U10').astype('U7')
                    for month in sorted(set(months)):
                        yes=months!=month;stability.append(dict(horizon=h,model=name,reference=reference,metric=metric,test='leave_evaluation_month_out',omitted=month,n=int(yes.sum()),gain=float(diff[yes].mean())))
                    for phase in range(h):
                        yes=np.array([position[d]%h==phase for d in dates]);stability.append(dict(horizon=h,model=name,reference=reference,metric=metric,test='fixed_observed_calendar_phase',omitted=str(phase),n=int(yes.sum()),gain=float(diff[yes].mean())))
                    for length in sorted(set([h,21,42])):
                        begin=int(np.argmax(np.convolve(diff,np.ones(length),mode='valid')));yes=np.ones(len(diff),bool);yes[begin:begin+length]=False
                        stability.append(dict(horizon=h,model=name,reference=reference,metric=metric,test='remove_most_favorable_block',omitted=dates[begin]+':'+dates[begin+length-1],n=int(yes.sum()),gain=float(diff[yes].mean())))
    write('analysis/original-horizon-comparison.csv',pd.DataFrame(rows));write('analysis/paired-family-intervals.csv.gz',pd.concat(bounds,ignore_index=True));write('analysis/original-stability.csv.gz',pd.DataFrame(stability))
    print('Original265/217 populations and bounded21/42-session family intervals completed.',flush=True)

def daily():
    f=pd.read_csv(OUT/'daily/cases.csv.gz');weekly=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');weekly=weekly[weekly.horizon.eq(5)&weekly.model.eq('V23_direction')].set_index('day').cohort
    f['cohort']=f.day.map(weekly).fillna('before_original_panels');f['target']=f.day
    rows=[];bounds=[]
    for name,g in f.groupby('model'):
        for scope,t in [('combined',g),('original_early',g[g.cohort.eq('early')]),('original_later',g[g.cohort.eq('later')])]:
            rows.append(dict(model=name,scope=scope,clock='native_0910',**summary(t)))
    for metric in ['brier','crps','log_loss','mae']:
        mat=f.pivot(index='day',columns='model',values=metric).sort_index();names=[n for n in mat if n!='zero_gjr_student']
        for b in [5,21]:
            x=block_intervals(mat.zero_gjr_student.to_numpy()[:,None]-mat[names].to_numpy(),b,SEED+b);x['model']=names;x['metric']=metric;bounds.append(x)
    write('analysis/daily-comparison.csv',pd.DataFrame(rows));write('analysis/daily-family-intervals.csv',pd.concat(bounds,ignore_index=True))
    books=load('daily/laws.npz');obs=pd.read_csv(OUT/'database/daily-observations.csv').set_index('day');risk=[]
    for r in f.itertuples():
        law=piece(books,int(r.law));z=np.log1p(law.atoms);mean=law.weights@z;variance=law.weights@np.square(z-mean);second=variance+mean*mean
        actual=float(obs.at[r.day,'daily_log']**2);ratio=max(actual,1e-10)/max(second,1e-10)
        rv=float(obs.at[r.day,'intraday_rv_5']);gap=float(obs.at[r.day,'overnight_log'])
        qv=rv*rv+gap*gap if np.isfinite(rv) else np.nan
        ratio_qv=qv/max(second,1e-10)
        risk.append(dict(day=r.day,model=r.model,second_moment=second,observed_squared_return=actual,second_moment_qlike=ratio-np.log(ratio)-1,
            observed_intraday_plus_gap_qv=qv,quadratic_variation_proxy_mae=abs(second-qv),quadratic_variation_proxy_qlike=ratio_qv-np.log(ratio_qv)-1 if np.isfinite(ratio_qv) and ratio_qv>0 else np.nan))
    risk=pd.DataFrame(risk);write('daily/volatility-cases.csv.gz',risk)
    write('analysis/daily-volatility-comparison.csv',risk.groupby('model',as_index=False).agg(n=('day','size'),n_intraday=('observed_intraday_plus_gap_qv','count'),second_moment_qlike=('second_moment_qlike','mean'),intraday_qv_proxy_mae=('quadratic_variation_proxy_mae','mean'),intraday_qv_proxy_qlike=('quadratic_variation_proxy_qlike','mean')))
    components=pd.read_csv(OUT/'daily/component-cases.csv.gz');result=[]
    for (clock,target,model),g in components.groupby(['clock','target_type','model']):result.append(dict(clock=clock,target_type=target,model=model,**summary(g)))
    write('analysis/component-comparison.csv',pd.DataFrame(result))
    for source,dest,groups,metrics in [
        ('daily/innovation-target-cases.csv.gz','analysis/innovation-comparison.csv',['model'],['innovation_mae','innovation_crps','innovation_sign_brier','extreme_brier']),
        ('daily/innovation-magnitude-cases.csv.gz','analysis/innovation-magnitude-comparison.csv',['target','model'],['mae','square','qlike']),
        ('models/state-forecast-cases.csv.gz','analysis/state-forecast-comparison.csv',['method','field'],['squared_error','absolute_error'])]:
        data=pd.read_csv(OUT/source);write(dest,data.groupby(groups,as_index=False)[metrics].mean())
    print('Daily,innovation,component,gap and dynamic-state evidence summarized.',flush=True)

def path_and_horizons():
    f=pd.read_csv(OUT/'paths/cases.csv.gz');metrics=[k for k in f if k.endswith(('_crps','_mae','_brier','_qlike','_cover80','_width80'))];rows=[];bounds=[]
    for (h,m),g in f.groupby(['horizon','model']):
        for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')])]:rows.append(dict(horizon=h,model=m,scope=scope,n=len(t),**{k:float(t[k].mean()) for k in metrics}))
    for h,g in f.groupby('horizon'):
        for metric in ['terminal_crps','rv_mae','range_crps','drawdown_crps','expansion_brier','contraction_brier','variance_qlike','up_touch_brier','down_touch_brier']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index();names=[m for m in mat if m!='zero_gjr_student']
            for b in [21,42]:
                x=block_intervals(mat.zero_gjr_student.to_numpy()[:,None]-mat[names].to_numpy(),b,SEED+h+b);x['model']=names;x['horizon']=h;x['metric']=metric;bounds.append(x)
    write('analysis/path-comparison.csv',pd.DataFrame(rows));write('analysis/path-family-intervals.csv.gz',pd.concat(bounds,ignore_index=True))
    legacy=pd.read_csv(V22/'india-protected-point-risk-cases.csv.gz');write('analysis/protected-point-risk.csv',legacy.groupby(['horizon','model','cutoff'],as_index=False).agg(n=('day','size'),mae=('mae','mean'),qlike=('qlike','mean'),expansion_brier=('brier','mean')))
    for source,dest,groups in [('primary/joint-marginals.csv.gz','analysis/joint-prefix-comparison.csv',['horizon','model','cohort']),('primary/segments.csv.gz','analysis/segment-comparison.csv',['first_session','last_session','model','cohort'])]:
        data=pd.read_csv(OUT/source);write(dest,data.groupby(groups,as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'),mae=('mae','mean'),coverage80=('cover80','mean'),width80=('width80','mean')))
    sim=pd.read_csv(OUT/'precision/cases.csv.gz')
    write('analysis/precision-summary.csv',sim.groupby(['horizon','model','draws'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'),range_crps=('range_crps','mean'),rv_mae=('rv_mae','mean')))
    pars=pd.read_csv(OUT/'precision/parameter-cases.csv.gz');x=pars[pars.parameter_draw.ge(0)].groupby(['day','horizon'],as_index=False).agg(mean_p=('p','mean'),parameter_probability_sd=('p','std'),minimum_p=('p','min'),maximum_p=('p','max'))
    write('analysis/parameter-propagation-summary.csv',x)
    print('Full joint paths,prefixes,decay segments and parameter precision summarized.',flush=True)

def main():endpoint();daily();path_and_horizons()
if __name__=='__main__':main()
