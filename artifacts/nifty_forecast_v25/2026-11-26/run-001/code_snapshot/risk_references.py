"""Reproject immutable complete V24 OHLC laws onto exactly matched risk targets."""
from .common import *
from .database import load
from .generate import actual_path,trailing_risk
from .laws import Law
from research.nifty_forecast_v23.paths import profile
from research.nifty_forecast_v24.evidence import block_intervals

def weighted_risk(path,weights,actual,h,trailing):
    p=profile(path);a={k:float(v[0]) for k,v in profile(actual).items()};row={}
    for k in ['terminal','rv','range','drawdown','path_high','path_low']:
        law=Law.build(p[k],weights);m=law.moments()[0];lo,hi=law.quantiles([.1,.9])
        row[k+'_crps']=law.crps(a[k]);row[k+'_mae']=abs(m-a[k]);row[k+'_mean']=m
        row[k+'_cover80']=int(lo<=a[k]<=hi);row[k+'_width80']=hi-lo
    for label,condition,event in [('expansion',p['rv']>1.25*trailing,a['rv']>1.25*trailing),('contraction',p['rv']<.8*trailing,a['rv']<.8*trailing),('range_tail',p['range']>(.04 if h==5 else .08),a['range']>(.04 if h==5 else .08))]:
        prob=float(weights@condition);row[label+'_p']=prob;row[label+'_brier']=(prob-event)**2
    ratio=(a['rv']/max(row['rv_mean'],1e-6))**2;row['variance_qlike']=ratio-np.log(ratio)-1
    barrier=.015 if h==5 else .04
    for side,col,cut in [('up',1,np.log1p(barrier)),('down',2,np.log1p(-barrier))]:
        hit=path[:,:,col]>=cut if side=='up' else path[:,:,col]<=cut
        observed=actual[0,:,col]>=cut if side=='up' else actual[0,:,col]<=cut
        first=np.where(hit.any(axis=1),hit.argmax(axis=1)+1,h+1);obs=int(observed.argmax()+1) if observed.any() else h+1
        row[side+'_touch_brier']=(float(weights@hit.any(axis=1))-(obs<=h))**2
        row[side+'_first_passage_crps']=Law.build(first,weights).crps(obs)
    return row

def main():
    f=load();pos={d:i for i,d in enumerate(f.index)};rows=[];sources=[]
    old=pd.read_csv(V24/'path-calibration-cases.csv.gz')
    for h in [5,21]:
        path=V24/f'path-support-{h}.npz';sources.append(dict(file=str(path.relative_to(ROOT)),sha256=sha(path)))
        with np.load(path) as z:
            days=z['days'];methods=z['methods'].tolist()
            for generator in z['generators']:
                support=z[str(generator)];weights=z[str(generator)+'_weights']
                for j,day in enumerate(days):
                    i=pos[str(day)];actual=actual_path(f,i,h);trailing=trailing_risk(f,i,h)
                    for method in ['unchanged','v23_shape']:
                        source=old[old.horizon.eq(h)&old.day.eq(day)&old.generator.eq(generator)&old.method.eq(method)].iloc[0]
                        w=weights[j,methods.index(method)];w=w/w.sum()
                        metrics=weighted_risk(support[j].astype(float),w,actual,h,trailing)
                        rows.append(dict(day=day,horizon=h,cohort=source.cohort,model='V24_path_'+str(generator)+'_'+method,clock='native_0910',source_path_clock_ns=int(source.source_path_clock_ns),target=source.target,trailing_risk=trailing,**metrics))
                print('Matched full-path reference:',h,generator,flush=True)
    table=pd.DataFrame(rows);write('reproduction/path-risk-reference-cases.csv.gz',table)
    all_=pd.concat([table,pd.read_csv(OUT/'paths/cases.csv.gz')],ignore_index=True);metrics=[k for k in table if k.endswith(('_crps','_mae','_brier','_qlike','_cover80','_width80'))]
    write('analysis/full-path-matched-comparison.csv',all_.groupby(['horizon','model'],as_index=False)[metrics].mean())
    bounds=[]
    for h,g in all_.groupby('horizon'):
        for metric in ['terminal_crps','rv_mae','range_crps','expansion_brier','variance_qlike','up_touch_brier','down_touch_brier']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index()
            for reference in ['V24_path_india_independent_days_unchanged','V24_path_constant_vol_diffusion_unchanged','V24_path_student_t_gjr_same_anchor_unchanged','V24_path_student_t_gjr_same_anchor_v23_shape']:
                names=[n for n in mat if not n.startswith('V24_path_')]
                for b in [21,42]:
                    ci=block_intervals(mat[reference].to_numpy()[:,None]-mat[names].to_numpy(),b,SEED+h+b)
                    ci['model']=names;ci['horizon']=h;ci['metric']=metric;ci['reference']=reference;bounds.append(ci)
    write('analysis/full-path-reference-intervals.csv.gz',pd.concat(bounds,ignore_index=True))
    # Preserve older192-draw V23 source clock and scores as their own reference.
    original=pd.read_csv(V23/'v23-path-cases.csv.gz');selected=original[original.model.isin(['india_independent_days','constant_vol_diffusion','student_t_gjr_same_anchor'])]
    cols=[c for c in ['terminal_crps','rv_mae','range_crps','drawdown_crps','expansion_brier','contraction_brier','qlike'] if c in selected]
    write('reproduction/original-v23-path-comparison.csv',selected.groupby(['horizon','model','clock'],as_index=False)[cols].mean())
    save('reproduction/full-path-reference-receipt.json',dict(recorded_at_utc=now(),cases=len(table),sources=sources,origin_match='Original265/217 dates, same official float64 OHLC actual paths as V25, same horizon-specific trailing RMS event thresholds.',laws='Every complete path support and every weight is retained without edits at the hash-pinned V24 source. V24 unchanged controls inherit original08:55 path information;09:10 sign corrections use only archived09:10 probabilities. They are carried forward with their source clocks, never described as observed09:10 reconstructions.',v23='Older192-draw08:55 V23 scores kept separately; V24 controls use1024 draws and therefore are separately identified.'))
    point_events()

def point_events():
    old=pd.read_csv(V22/'india-protected-point-risk-cases.csv.gz');new=pd.read_csv(OUT/'paths/cases.csv.gz');rows=[];bounds=[]
    for h in [5,21]:
        reference='fixed_iv_rv' if h==5 else 'student_EGARCH'
        ref=old[old.horizon.eq(h)&old.model.eq(reference)].set_index('day').sort_index()
        targets=old[old.horizon.eq(h)].groupby('day').actual_expand.nunique();assert targets.max()==1
        table=new[new.horizon.eq(h)].pivot(index='day',columns='model',values='expansion_brier').sort_index()
        assert list(ref.index)==list(table.index)
        names=table.columns.tolist();delta=ref.brier.to_numpy()[:,None]-table.to_numpy()
        for b in [21,42]:
            ci=block_intervals(delta,b,SEED+h+b);ci['model']=names;ci['horizon']=h;ci['reference']='V22_point_'+reference;ci['source_clock']='08:55_carried_to09:10';bounds.append(ci)
        for name,g in old[old.horizon.eq(h)].groupby('model'):
            rows.append(dict(horizon=h,model=name,source_clock='08:55',n=len(g),volatility_mae=float(g.mae.mean()),variance_qlike=float(g.qlike.mean()),expansion_brier=float(g.brier.mean())))
    write('analysis/protected-point-risk-identities.csv',pd.DataFrame(rows))
    write('analysis/point-expansion-reference-intervals.csv',pd.concat(bounds,ignore_index=True))
    save('reproduction/point-risk-identity-receipt.json',dict(recorded_at_utc=now(),source=str((V22/'india-protected-point-risk-cases.csv.gz').relative_to(ROOT)),sha256=sha(V22/'india-protected-point-risk-cases.csv.gz'),weekly_volatility='offshore_plus_domestic',weekly_expansion='fixed_iv_rv',monthly_volatility='GJR',monthly_expansion='student_EGARCH',warning='These are four separate protected task-specific identities, not one weekly and one monthly model. Point probabilities do not supply a complete OHLC law.'))

if __name__=='__main__':main()
