"""Only dated first-stage predictions can enter geometry-informed endpoints."""
from .common import *
from .models import ridge_fit,apply
from .laws import load,piece,store,score,sign_projection,Law

FEATURES=dict(risk_only=['rv_mean','range_mean','drawdown_mean'],geometry=['efficiency_pred','normalized_range_pred','variance_hhi_pred','excursion_imbalance_pred'],geometry_magnitude=['efficiency_pred','normalized_range_pred','variance_hhi_pred','excursion_imbalance_pred'])
def main():
    if (OUT/'stack/cases.csv.gz').exists():raise RuntimeError('Preserve stack study')
    q=pd.read_csv(OUT/'reproduction/endpoint-cases.csv.gz');q=q[(q.horizon.eq(5)&q.model.eq('V23_direction'))|(q.horizon.eq(21)&q.model.eq('V23_sign'))]
    first=pd.read_csv(OUT/'models/chronological-geometry-predictions.csv.gz');first=first[first.model.eq('geometry_tilt')].copy()
    first['rv_mean']=first.rv_pred;first['range_mean']=first.range_pred;first['drawdown_mean']=first.drawdown_pred
    book=load('reproduction/endpoint-laws.npz');rows=[];laws=[];fits=[]
    for h,g in q.groupby('horizon'):
        g=g.sort_values('day').reset_index(drop=True);fx=first[first.horizon.eq(h)].set_index('day').reindex(g.day)
        assert fx.efficiency_pred.notna().all() and (fx.latest_mature_ns.to_numpy()<g.issue_ns.to_numpy()).all()
        for i,r in g.iterrows():
            parent=piece(book,int(r.law));tr=np.flatnonzero((g.mature_ns.to_numpy()<int(r.issue_ns))&(np.arange(len(g))<i))[-126:]
            for name,columns in FEATURES.items():
                law=parent;status='identity_warmup';m=None
                if len(tr)>=34:
                    x=fx[columns].to_numpy();response=g.actual.gt(0).to_numpy(float)-g.p.to_numpy()
                    if name=='geometry_magnitude':
                        baseline=np.array([piece(book,int(j)).weights@abs(piece(book,int(j)).atoms) for j in g.law]);response=np.clip(g.actual.abs().to_numpy()/np.maximum(baseline,.001)-1,-2,3)
                    m=ridge_fit(x[tr],response[tr]);correction=float(.5*apply(m,x[i]))
                    if name=='geometry_magnitude':
                        factor=float(np.clip(1+correction,.8,1.2));logs=np.log1p(parent.atoms);median=float(np.log1p(parent.quantiles([.5])[0]));law=Law.build(np.expm1(median+factor*(logs-median)),parent.weights);status='bounded_logwidth_map'
                    else:law,status=sign_projection(parent,float(np.clip(parent.positive()+np.clip(correction,-.05,.05),.02,.98)))
                    fits.append(dict(day=r.day,horizon=h,model=name,training=tr,latest_mature_ns=int(g.mature_ns.iloc[tr].max()),columns=columns,model_state=m,first_stage_model='geometry_tilt',correction=correction))
                rows.append(dict(day=r.day,horizon=h,target=r.target,cohort=r.cohort,clock='native_0910',model='stack_'+name,law=len(laws),active=m is not None,n_train=len(tr),status=status,**score(law,float(r.actual),h)));laws.append(law)
    write('stack/cases.csv.gz',pd.DataFrame(rows));store('stack/laws.npz',laws);save('stack/fitted-states.json',fits)
    save('stack/contract.json',dict(recorded_at_utc=now(),first_stage_source='models/chronological-geometry-predictions.csv.gz',first_stage_sha256=sha(OUT/'models/chronological-geometry-predictions.csv.gz'),features=FEATURES,second_stage='Past126fullymaturedprotectedparentforecasts,min34;identitywarmupretainedonfull265/217. Native09:10usingfirststage08:55data. Ridge125,halfshrink,signδbounded±.05,widthfactor.8..1.2. No realizedfuturegeometry everentersfeatures.',interpretation='Endpoint-only postprocessing, not a jointpathlaw. Risk-onlystack is the incremental control. H10geometrynull doesnotautomaticallycovertheseendpointstackers; no independent or cumulative-search-adjusted superiorityclaim.'))
    print('Chronological geometry/risk endpoint stacks:',len(rows),'laws.',flush=True)
if __name__=='__main__':main()
