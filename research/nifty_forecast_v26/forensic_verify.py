"""Independent finite-law and full-path information checks for the forensic lane."""
import gzip,joblib
from .forensic_common import *
from .ablation_simulator import simulate_ablation,ARMS
from research.nifty_forecast_v25.database import load

def main():
    with gzip.open(OUT/'ablations/path-recipes.json.gz','rt') as f:new=json.load(f)
    with gzip.open(V25/'paths/recipes.json.gz','rt') as f:old=json.load(f)
    lookup={(r['day'],r['model']):r['path_sha256'] for r in old};matched={}
    for arm,previous in [('unchanged_VAR','state_fitted_var_gjr'),('zero_location_Student_GJR','zero_gjr_student')]:
        check=[r for r in new if r['arm']==arm]
        for r in check:assert r['path_sha256']==lookup[r['day'],previous],(r['day'],arm)
        matched[arm]=len(check)
    f=load();states=joblib.load(V25/'models/preparation.joblib')['states'];dates=sorted({r['day'] for r in new});sentinels=[]
    for day in [dates[0],dates[len(dates)//2],dates[-1]]:
        i=f.index.get_loc(day);poison=f.copy();columns=poison.select_dtypes(include='number').columns
        poison.loc[poison.index[i:],columns]=999999.
        for arm in ['unchanged_VAR','zero_location_joint_GJR','independent_state_innovations','joint_residual_contiguous_blocks']:
            p,r=simulate_ablation(states[i],f,i,arm,256);q,s=simulate_ablation(states[i],poison,i,arm,256);np.testing.assert_array_equal(p,q);sentinels.append(dict(day=day,arm=arm,draws=256,future_source_poison_unchanged=True))
    books=[]
    for cases,bookname in [('ablations/cases.csv.gz','ablations/endpoint-laws.npz'),('uncertainty/cases.csv.gz','uncertainty/endpoint-laws.npz'),('uncertainty/numerical-cases.csv.gz','uncertainty/numerical-endpoint-laws.npz')]:
        table=pd.read_csv(OUT/cases);book=loadbook(OUT/bookname);a,w,o=book;assert len(o)==len(table)+1;maximum=0.
        for r in table.itertuples():
            law=piece(book,int(r.law));assert np.isfinite(law.atoms).all() and (law.atoms>-1).all() and np.min(law.weights)>=0
            maximum=max(maximum,abs(cdf_crps(law,float(r.actual))-r.crps),abs(law.positive()-r.p),abs(law.moments()[0]-r.mean),abs(law.weights.sum()-1))
        assert maximum<1e-11;books.append(dict(cases=cases,laws=len(table),atoms=len(a),maximum_independent_cdf_or_mass_error=maximum))
    mixture_table=pd.read_csv(OUT/'uncertainty/cases.csv.gz');mixture_book=loadbook(OUT/'uncertainty/endpoint-laws.npz');mixtures=0
    for _,g in mixture_table.groupby(['day','horizon','model']):
        conditional=g[g.parameter_draw.ge(0)];row=g[g.parameter_draw.eq(-1)].iloc[0]
        values=np.sort(np.concatenate([piece(mixture_book,int(r.law)).atoms for r in conditional.itertuples()]));law=piece(mixture_book,int(row.law));np.testing.assert_array_equal(values,law.atoms)
        np.testing.assert_allclose(law.weights,np.full(len(values),1/len(values)),atol=1e-16,rtol=0);mixtures+=1
    support_count=0
    for arm in ['zero_location_joint_GJR','independent_state_innovations']:
        with np.load(OUT/f'ablations/joint-{arm}.npz') as z:
            for day,p in zip(z['days'],z['ohlc_log_relative']):
                assert np.isfinite(p).all() and (p[:,:,1]>=np.maximum(p[:,:,0],p[:,:,3])).all() and (p[:,:,2]<=np.minimum(p[:,:,0],p[:,:,3])).all()
                r=next(r for r in new if r['day']==day and r['arm']==arm);assert hashlib.sha256(p.tobytes()).hexdigest()==r['path_sha256'];support_count+=1
    save('ablations/independent-verification.json',dict(recorded_at_utc=now(),byte_exact_original_V25_joint_laws=matched,books=books,exact_persistent_parameter_mixtures=mixtures,full_OHLC_saved_laws_checked=support_count,future_information_sentinels=sentinels,source_hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'research/nifty_forecast_v26/ablation_simulator.py',V25/'models/preparation.joblib',V25/'database/daily-observations.csv']}))
    print('Forensic verification passed:',sum(r['laws'] for r in books),'finite laws;',matched,'old fullpaths;',len(sentinels),'futurepoison tests.',flush=True)

if __name__=='__main__':main()
