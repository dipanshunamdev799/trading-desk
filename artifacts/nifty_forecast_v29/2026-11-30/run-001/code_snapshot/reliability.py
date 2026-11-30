"""Matured-only forecast-error prediction and predetermined information coverage."""
from .common import *
from .data import features,parents
from .fit import *
import gzip

def main():
    if (OUT/'reliability/cases.csv.gz').exists():raise RuntimeError('Preserve reliability experiment')
    d=read_csv(OUT/'endpoints/cases.csv.gz');fam=read_csv(OUT/'disagreement/family-probabilities.csv')
    rows=[];states=[];select=[];bins=[];null=[]
    for h in [5,21]:
        e,_=parents(h);family=fam[fam.horizon.eq(h)].set_index('day').reindex(e.day)
        probs=[]
        for clock in ['preauction_0855',*LATE]:
            name='no_update' if clock=='preauction_0855' else 'clock_update'
            z=d[d.horizon.eq(h)&d.clock.eq(clock)&d.model.eq(name)].set_index('day').reindex(e.day)
            f=features(clock).reindex(e.day);valid=z.p.notna().to_numpy();tr=mature_sets(e,f.decision_ns.to_numpy(np.int64));tr=[t[valid[t]] for t in tr]
            probs.append(z.p.to_numpy());spread=np.nanstd(probs,axis=0)
            raw=f[['GIFT','global_d1','breadth','sector','iv']+(['gap_z','trend_z','log_rv_ratio'] if clock in LATE else [])].to_numpy()
            ood=np.zeros(len(e));recent=np.zeros(len(e));bias=np.zeros(len(e));truth=z.actual.to_numpy()>0
            for i,t in enumerate(tr):
                if len(t)<40:continue
                A,q,_=transform(raw[t],raw[i]);ood[i]=float(np.mean(q[1:]**2)) if len(q)>1 else 0
                last=t[-20:];recent[i]=np.mean((truth[last]-z.p.to_numpy()[last])**2);bias[i]=np.mean(truth[last]-z.p.to_numpy()[last])
            base=np.c_[z.p,z.p*(1-z.p),z.width80]
            extra=np.c_[base,ood,family.disagreement,spread,recent,bias]
            y=z.brier.to_numpy();crps=z.crps.to_numpy()
            scores={}
            for label,X in [('confidence_width',base),('conditional_error',extra)]:
                pred,st=linear_series(y,X,tr,fallback=np.nan,pen=20,states=True);pred=np.clip(pred,0,1)
                cp,cst=linear_series(crps,X,tr,fallback=np.nan,pen=20,states=True);cp=np.maximum(cp,0)
                states += [dict(horizon=h,clock=clock,model=label,target='Brier',**s) for s in st]
                states += [dict(horizon=h,clock=clock,model=label,target='CRPS',**s) for s in cst]
                scores[label]=pred
                for i in np.flatnonzero(valid):
                    if not np.isfinite(pred[i]):continue
                    rows.append(dict(day=e.day.iloc[i],horizon=h,cohort=e.cohort.iloc[i],clock=clock,model=label,n_train=len(tr[i]),actual_brier=y[i],predicted_brier=pred[i],brier_error_mse=(y[i]-pred[i])**2,actual_crps=crps[i],predicted_crps=cp[i],crps_error_mse=(crps[i]-cp[i])**2,confidence=abs(z.p.iloc[i]-.5),width=z.width80.iloc[i],ood=ood[i],family_disagreement=family.disagreement.iloc[i],clock_disagreement=spread[i],recent_calibration=recent[i],recent_bias=bias[i]))
            confidence=-abs(z.p.to_numpy()-.5)
            for label,risk in [('conditional_error',scores['conditional_error']),('confidence_only',confidence)]:
                for nominal in [1.,.9,.8,.7,.6]:
                    for i in np.flatnonzero(valid):
                        t=tr[i];hist=t[np.isfinite(risk[t])];active=len(hist)>=40 and np.isfinite(risk[i]);threshold=np.quantile(risk[hist],nominal) if active and nominal<1 else np.inf
                        keep=nominal==1 or not active or risk[i]<=threshold
                        select.append(dict(day=e.day.iloc[i],horizon=h,cohort=e.cohort.iloc[i],clock=clock,criterion=label,nominal_coverage=nominal,retained=bool(keep),threshold=threshold if np.isfinite(threshold) else np.nan,active=bool(active),threshold_training_n=len(hist),risk=risk[i],p=z.p.iloc[i],actual=z.actual.iloc[i],brier=z.brier.iloc[i],crps=z.crps.iloc[i],log_loss=z.log_loss.iloc[i],correct=z.correct.iloc[i],cover80=z.cover80.iloc[i],width80=z.width80.iloc[i]))
            diagnostics={'confidence':abs(z.p.to_numpy()-.5),'width':z.width80.to_numpy(),'OOD':ood,'family_disagreement':family.disagreement.to_numpy(),'clock_disagreement':spread,'recent_calibration':recent,'departure_historical':abs(z.p.to_numpy()-.5),'predicted_error':scores['conditional_error']}
            for variable,values in diagnostics.items():
                for i in np.flatnonzero(valid):
                    t=tr[i];t=t[np.isfinite(values[t])]
                    if len(t)<40 or not np.isfinite(values[i]):continue
                    cuts=np.quantile(values[t],[.25,.5,.75]);b=int(np.searchsorted(cuts,values[i],side='left'))
                    bins.append(dict(day=e.day.iloc[i],horizon=h,cohort=e.cohort.iloc[i],clock=clock,variable=variable,bin=b,value=values[i],lower=cuts[max(0,b-1)] if b>0 else np.nan,upper=cuts[min(2,b)] if b<3 else np.nan,p=z.p.iloc[i],actual_up=int(truth[i]),brier=y[i],crps=crps[i],log_loss=z.log_loss.iloc[i],cover80=z.cover80.iloc[i],n_train=len(t)))
            # Saved null design: permute extra residuals conditionally on simple-confidence inputs.
            np.savez_compressed(target(f'reliability/design-{h}-{clock}.npz'),base=base,extra=extra,truth=y,crps=crps,valid=valid,decision=f.decision_ns.to_numpy(np.int64),mature=e.mature_ns.to_numpy(np.int64),days=e.day.to_numpy(dtype='U10'))
            print('Reliability/coverage',h,clock,flush=True)
    write('reliability/cases.csv.gz',pd.DataFrame(rows));write('reliability/conditional-casebook.csv.gz',pd.DataFrame(bins));write('selective/cases.csv.gz',pd.DataFrame(select))
    with gzip.open(target('reliability/fitted-states.json.gz'),'wt',encoding='utf-8') as z:json.dump(clean(states),z,allow_nan=False,separators=(',',':'))
    save('reliability/definition.json',dict(not_confidence_by_definition=True,target='Future realizedBrierloss andCRPSerror;compareMSEagainstp,p(1-p),width-only predictor',threshold='Only earlier fully matured forecasts;trainquantilesrefreshedchronologically. Until40 matured OOSrisks,retainall andflagwarmup.',selection='100/90/80/70/60% nominal; realizedcoveragecan differ. Informationalonly,nooperationalgate.',OOD='Mean squared clipped training-standardized currentinput;proxy forfeatureunfamiliarity,notarealprobability',families='Meaningfully different archivedmodels share marketdata; noassumptionofstatisticalindependence'))

if __name__=='__main__':main()
