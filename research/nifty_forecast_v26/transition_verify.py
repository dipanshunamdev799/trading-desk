"""Independent finite-law/target/maturity checks for H04 transition controls."""
import gzip,joblib,copy
from .forensic_common import *
from .transitions import normal_filter,NORMAL_ABS
from research.nifty_forecast_v25 import generate as original

def main():
    checks=[]
    for casefile,lawfile in [('cases.csv.gz','endpoint-laws.npz'),('factorial-cases.csv.gz','factorial-endpoint-laws.npz')]:
        table=pd.read_csv(OUT/'transitions'/casefile);book=loadbook(OUT/'transitions'/lawfile);maximum=0.
        for r in table.itertuples():
            law=piece(book,int(r.law));assert np.isfinite(law.atoms).all() and (law.atoms>-1).all() and (law.weights>=0).all()
            maximum=max(maximum,abs(cdf_crps(law,float(r.actual))-r.crps),abs(law.positive()-r.p),abs(law.moments()[0]-r.mean),abs(law.weights.sum()-1))
        assert maximum<1e-11;checks.append(dict(cases=casefile,laws=len(table),maximum_independent_cdf_or_mass_error=maximum))
    with gzip.open(V25/'paths/recipes.json.gz','rt') as f:old=json.load(f)
    old={(x['day'],x['model']):x['path_sha256'] for x in old};recipes=json.loads((OUT/'transitions/path-recipes.json').read_text());exact=[]
    for row in recipes:
        model={'Student6_EGARCH':'zero_egarch_student','Student6_GJR':'zero_gjr_student'}.get(row['model'])
        if model:assert row['path_sha256']==old[row['day'],model];exact.append((row['day'],model))
    prep=joblib.load(OUT/'database/preparation.joblib');frame=prep['frame'];oldprep=joblib.load(V25/'models/preparation.joblib');fits=json.loads((OUT/'transitions/gaussian-monthly-fits.json').read_text());mature=[]
    for month,fit in fits.items():
        first=min(i for i,s in oldprep['states'].items() if s['day'].startswith(month));ix=np.asarray(fit['training'],int);latest=int(frame.mature_ns.iloc[ix].max());assert latest<int(frame.snapshot_ns.iloc[first]);mature.append(dict(month=month,training_labels=len(ix),last_training=fit['fit_last'],latest_maturity_ns=latest,first_snapshot_ns=int(frame.snapshot_ns.iloc[first])))
    original.SPECS['V26_VerifyNormal']=('zero','egarch','normal','hold');sentinels=[]
    days=sorted({x['day'] for x in recipes})
    for day in [days[0],days[len(days)//2],days[-1]]:
        i=frame.index.get_loc(day);fit=fits[day[:7]];p=copy.deepcopy(fit['parameters']);p['next_variance']=float(normal_filter(frame.daily_log.iloc[int(fit['training'][0]):i].to_numpy()*100,p,p['initial'])[-1])/10000;p['mu']+=p['alpha']*(.75-NORMAL_ABS)/(1-p['beta']);ss=copy.deepcopy(oldprep['states'][i]);ss['process']['egarch']=p
        poison=frame.copy();cols=poison.select_dtypes(include='number').columns;poison.loc[poison.index[i:],cols]=999999.
        a,_=original.simulate(ss,frame,i,'V26_VerifyNormal',256);b,_=original.simulate(ss,poison,i,'V26_VerifyNormal',256);np.testing.assert_array_equal(a,b);sentinels.append(dict(day=day,complete_OHLC_future_poison_unchanged=True,draws=256))
    canonical=pd.read_csv(OUT/'transitions/canonical-transition-cases.csv.gz')
    with np.load(OUT/'transitions/transition-event-support.npz',allow_pickle=False) as z:
        values=z['values'];assert np.isfinite(values).all() and values.shape==(len(canonical),3,1024)
        for r in canonical.itertuples():
            rv,first,last=values[r.event_law];probs=dict(expand25=np.mean(rv>=1.25*r.trailing_rms),expand50=np.mean(rv>=1.5*r.trailing_rms),contract20=np.mean(rv<=.8*r.trailing_rms),high_state=np.mean(rv>=r.highcut),persist_high=np.mean((first>=r.highcut)&(last>=r.highcut)),enter_high=float(r.enter_high_eligible)*np.mean(rv>=r.highcut))
            for name,p in probs.items():assert abs(p-getattr(r,name+'_p'))<1e-15
    point=pd.read_csv(OUT/'reproduction/point-risk-cases.csv.gz');point_error=max(float(abs((point.pred_vol-point.actual_vol).abs()-point.mae).max()),float(abs((point.p-point.actual_expand)**2-point.brier).max()))
    assert point_error<1e-12
    save('transitions/independent-verification.json',dict(recorded_at_utc=now(),endpoint_books=checks,exact_old_Student_full_path_instances=len(exact),unique_old_Student_full_paths=len(set(exact)),Gaussian_monthly_maturity_checks=mature,Gaussian_future_information_sentinels=sentinels,canonical_probability_laws_verified=len(canonical),point_reference_rows=len(point),point_reference_maximum_recomputed_error=point_error,canonical_reprojection_receipt='transitions/canonical-receipt.json',status='passed'))
    print('Transitionverificationpassed:',sum(c['laws'] for c in checks),'endpointlaws;',len(canonical),'canonicaleventlaws;',len(fits),'Gaussianmaturitychecks.',flush=True)
if __name__=='__main__':main()
