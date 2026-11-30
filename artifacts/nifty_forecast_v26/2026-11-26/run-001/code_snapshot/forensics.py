"""Exact V25 endpoint/path reproduction and immutable predecessor custody."""
import joblib
from .forensic_common import *
from research.nifty_forecast_v25.generate import simulate,actual_path,trailing_risk
from research.nifty_forecast_v25.database import load

def main():
    if (OUT/'reproduction/receipt.json').exists():raise RuntimeError('Preserve completed V26 reproduction')
    manifest=json.loads((V25/'manifest.json').read_text());custody=[]
    for base,key in [(V25,'files'),(ROOT,'code'),(ROOT,'related_files')]:
        for row in manifest[key]:
            p=base/row['path'];assert sha(p)==row['sha256'],str(p);custody.append(dict(path=str(p.relative_to(ROOT)),sha256=row['sha256'],scope=key))
    custody.append(dict(path=str((V25/'manifest.json').relative_to(ROOT)),sha256=sha(V25/'manifest.json'),scope='manifest'))
    write('reproduction/v25-custody.csv',pd.DataFrame(custody))
    rows=[];laws=[];errors=[]
    sources=[('reproduction/benchmark-cases.csv.gz','reproduction/benchmark-laws.npz','all'),('primary/cases.csv.gz','primary/laws.npz','mixture'),('reproduction/path-endpoint-reference-cases.csv.gz','reproduction/path-endpoint-reference-laws.npz','path')]
    for cases,bookfile,kind in sources:
        f=pd.read_csv(V25/cases);book=loadbook(V25/bookfile)
        if kind=='mixture':f=f[f.horizon.eq(5)&f.model.eq('direct75_state_fitted_var_gjr25')]
        maximum=0.
        for r in f.to_dict('records'):
            law=piece(book,int(r['law']));z=score(law,float(r['actual']),int(r['horizon']));maximum=max(maximum,abs(cdf_crps(law,float(r['actual']))-r['crps']),abs(law.positive()-r['p']),abs(law.weights.sum()-1),abs(law.moments()[0]-r['mean']))
            r['source_cases']=str((V25/cases).relative_to(ROOT));r['source_law']=int(r['law']);r['law']=len(laws)
            if kind=='mixture':r['model']='V25_direct75_VAR25'
            if kind=='path':r['model']='V24_StudentGJR_sign_path'
            rows.append(r);laws.append(law)
        assert maximum<2e-11;errors.append(dict(source=cases,cases=len(f),independent_cdf_max_error=maximum))
    table=pd.DataFrame(rows);write('reproduction/endpoint-cases.csv.gz',table);store('reproduction/endpoint-laws.npz',laws)
    write('reproduction/endpoint-summary.csv',table.groupby(['horizon','model','clock'],dropna=False,as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'),p=('p','mean')))
    f=load();states=joblib.load(V25/'models/preparation.joblib')['states'];oldrisk=pd.read_csv(V25/'paths/cases.csv.gz');replays=[];risk=[]
    for name in ['zero_gjr_student','state_fitted_var_gjr']:
        with np.load(V25/f'paths/joint-{name}.npz') as z:
            for day,p in zip(z['days'],z['ohlc_log_relative']):
                i=f.index.get_loc(str(day))
                if len(replays)<6 and list(z['days']).index(day) in [0,132,264]:
                    new,recipe=simulate(states[i],f,i,name);np.testing.assert_array_equal(new,p);replays.append(dict(day=str(day),model=name,path_sha256=recipe['path_sha256']))
                for r in oldrisk[oldrisk.day.eq(day)&oldrisk.model.eq(name)].itertuples():
                    v=path_scores(p[:,:r.horizon].astype(float),actual_path(f,i,r.horizon),r.horizon,trailing_risk(f,i,r.horizon))
                    for k in ['terminal_crps','rv_mae','range_crps','expansion_brier']:assert abs(v[k]-getattr(r,k))<2e-12,(day,name,k)
                    risk.append(dict(day=day,horizon=r.horizon,cohort=r.cohort,model='V25_'+name,clock='native_0910',**v))
    # EGARCH paths are deterministic recipes rather than directly saved supports.
    for day,g in oldrisk[oldrisk.model.eq('zero_egarch_student')].groupby('day'):
        i=f.index.get_loc(day);p,recipe=simulate(states[i],f,i,'zero_egarch_student')
        for r in g.itertuples():
            v=path_scores(p[:,:r.horizon].astype(float),actual_path(f,i,r.horizon),r.horizon,trailing_risk(f,i,r.horizon))
            for k in ['terminal_crps','rv_mae','range_crps','expansion_brier']:assert abs(v[k]-getattr(r,k))<2e-12
            risk.append(dict(day=day,horizon=r.horizon,cohort=r.cohort,model='V25_zero_egarch_student',clock='native_0910',**v))
    # All three1024-draw V24 controls and sign-weighted variants, using the exact
    # same official outcomes/thresholds; keep the inherited source clock.
    source=pd.read_csv(V24/'path-calibration-cases.csv.gz')
    for h in [5,21]:
        with np.load(V24/f'path-support-{h}.npz') as z:
            methods=z['methods'].tolist()
            for generator in z['generators']:
                paths=z[str(generator)];weights=z[str(generator)+'_weights']
                for j,day in enumerate(z['days']):
                    i=f.index.get_loc(str(day))
                    for method in ['unchanged','v23_shape']:
                        r=source[source.horizon.eq(h)&source.day.eq(day)&source.generator.eq(generator)&source.method.eq(method)].iloc[0]
                        v=path_scores(paths[j].astype(float),actual_path(f,i,h),h,trailing_risk(f,i,h),weights[j,methods.index(method)])
                        risk.append(dict(day=day,horizon=h,cohort=r.cohort,model='V24_'+str(generator)+'_'+method,clock='native_0910',source_path_clock_ns=int(r.source_path_clock_ns),**v))
    risk=pd.DataFrame(risk);write('reproduction/path-cases.csv.gz',risk)
    metrics=[k for k in risk if k.endswith(('_crps','_mae','_brier','_qlike','_width80','_cover80'))]
    summary=risk.groupby(['horizon','model'],as_index=False)[metrics].mean();write('reproduction/path-summary.csv',summary)
    point=pd.read_csv(V22/'india-protected-point-risk-cases.csv.gz');write('reproduction/point-risk-cases.csv.gz',point)
    write('reproduction/point-risk-summary.csv',point.groupby(['horizon','model','cutoff'],as_index=False).agg(n=('day','size'),volatility_mae=('mae','mean'),expansion_brier=('brier','mean'),variance_qlike=('qlike','mean')))
    save('reproduction/receipt.json',dict(recorded_at_utc=now(),v25_custody_entries=len(custody),endpoint_laws=len(table),independent_endpoint_checks=errors,exact_joint_path_replays=replays,path_projection_cases=len(risk),threshold='Original past-h annualized RMS; return-location features retain trailing21 sampleSD. All actuals official float64 OHLC, original265/217populations.',clocks='V25native09:10. V24unchanged path support inherits08:55 information; signweightsaddarchived09:10correction. Protectedpoint-risk08:55carriedforward, sourceclockpreserved.',predecessor_writers_invoked=False))
    doc='# V26 — Reproduction and benchmarks\n\nThe corrected V25 endpoint and path laws reproduce on the original265weekly/217monthly origins. Exact law identity and source custody are engineering checks, not independent forecasting evidence.\n\n'+md(pd.read_csv(OUT/'reproduction/endpoint-summary.csv'))
    doc+='\nFull OHLC projections, using exactly matched outcomes and original horizon-specific RMS thresholds:\n\n'+md(summary,['horizon','model','terminal_crps','rv_mae','range_crps','expansion_brier'])
    doc+='\nFour distinct protected point-risk identities remain separate: weekly offshore_plus_domestic volatility MAE0.036469, weekly fixed_iv_rv expansion Brier0.152707, monthly GJR volatility MAE0.033179, monthly student_EGARCH expansion Brier0.172872. Point-risk probabilities do not supply complete OHLC support. V24 Student/GJR sign-path endpoint CRPS0.022693259 is not the V23 direct sign law0.022751. The V25 direct/VAR mixture is an endpoint-only mixture; no joint path is implied.\n\nV25 sampling units are retained: rolling21 sampleSD for normalized daily location and endogenous SD feature, conditional GJR SD for noise; event thresholds use past5/past21 RMS. Withdrawn first-pass models are never loaded. Historical observations remain exposed. The raw close-to-close drawdown definition is unchanged; daily OHLC cannot identify intrabar ordering.\n\n[Source custody](reproduction/v25-custody.csv) · [Endpoint laws](reproduction/endpoint-laws.npz) · [Exact keys/clocks](reproduction/endpoint-cases.csv.gz) · [All path projections](reproduction/path-cases.csv.gz) · [Receipt](reproduction/receipt.json)\n'
    (OUT/'V26_REPRODUCTION_AND_BENCHMARKS.md').write_text(doc,encoding='utf-8')
    print('V26 exact reproduction complete:',len(table),'endpoint laws;',len(risk),'path projections.',flush=True)

if __name__=='__main__':main()
