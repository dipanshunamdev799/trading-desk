"""Registered walk-forward probability, shape and threshold experiments."""
import gzip
from scipy.special import expit,logit
from scipy.stats import norm,t as student_t
from .common import *
from .laws import Law,mix,logshape,score,sign_projection,shape_map,mean_preserving_sign,store,load,piece
from .calibration import logistic_fit,logistic_predict,block_weights
from .data import inputs,FEATURES,PARENT

def decreasing(values):
    groups=[]
    for value in values:
        groups.append([float(value),1])
        while len(groups)>1 and groups[-2][0]<groups[-1][0]:
            b,nb=groups.pop();a,na=groups.pop();groups.append([(a*na+b*nb)/(na+nb),na+nb])
    return np.array([v for v,n in groups for _ in range(n)])

def delayed_probability(p,shape,i,delay=5):
    if i<delay:return float(p[i])
    return float(np.clip(p[i]+shape[i-delay]-p[i-delay],EPS,1-EPS))

def threshold_law(parent,hist,bounds,exceed,points):
    tail_lo=max(-.999,min(parent.atoms.min(),np.min(hist),bounds[0]-max(.01,bounds[1]-bounds[0])))
    tail_hi=max(parent.atoms.max(),np.max(hist),bounds[-1]+max(.01,bounds[-1]-bounds[-2]))
    edges=np.r_[tail_lo,bounds,tail_hi]
    mass=np.maximum(0,np.r_[1-exceed[0],exceed[:-1]-exceed[1:],exceed[-1]])
    atoms=np.concatenate([a+(b-a)*(np.arange(points)+.5)/points for a,b in zip(edges[:-1],edges[1:])])
    law=Law.build(atoms,np.repeat(mass/points,points))
    np.testing.assert_allclose([1-law.cdf(z) for z in bounds],exceed,atol=3e-12,rtol=0)
    return law

def descriptive(law):
    a,w=law.atoms,law.weights
    log=np.log1p(a);lm=float(w@log);mean,var=law.moments()
    lm3=float(w@(log-lm)**3);lv=float(w@(log-lm)**2)
    positive,negative=a>0,a<0
    pos=float(w[positive].sum());neg=float(w[negative].sum())
    lo,med,hi=np.log1p(law.quantiles([.1,.5,.9]))
    return dict(mean_log=lm,median_log=float(med),variance_log=lv,skewness_log=lm3/max(lv,1e-12)**1.5,
        positive_mass=pos,negative_mass=neg,zero_mass=float(w[a==0].sum()),interdecile_log=float(hi-lo),
        conditional_positive=float(w[positive]@a[positive]/pos) if pos else np.nan,
        conditional_negative=float(w[negative]@a[negative]/neg) if neg else np.nan,
        downside_semivariance=float(w@np.minimum(a,0)**2),upside_semivariance=float(w@np.maximum(a,0)**2))

def main():
    register()
    if (OUT/'probability-cases.csv.gz').exists():raise RuntimeError('Completed experiment preserved; use a new registered run')
    rows=[];laws=[];fitted=[];training=[];thresholds=[];constraints=[];uncertainty=[]
    for h in HORIZONS:
        frame,parents,shapes,donors,state,risk=inputs(h)
        n=len(frame);y=frame.actual.to_numpy();p=np.array([a.positive() for a in parents]);sp=np.array([a.positive() for a in shapes])
        prior_means=np.array([a.moments()[0] for a in parents]);mids=np.array([float(a.quantiles(.5)) for a in parents])
        ds=np.array([logshape(a)[1] for a in parents])
        xx=state[FEATURES].to_numpy(float)
        known=donors.mature_ns.to_numpy(np.int64);issue=frame.issue_ns.to_numpy(np.int64);mature=frame.mature_ns.to_numpy(np.int64)
        fixed=np.array([-.03,-.02,-.01,0,.01,.02,.03] if h==5 else [-.10,-.05,-.03,0,.03,.05,.10])
        qbounds={'fixed':np.tile(fixed,(n,1)),'scaled':np.array([-1.5,-1.,-.5,0,.5,1.,1.5])[None,:]*np.maximum(.002,risk.pred_vol.to_numpy()*np.sqrt(h/252))[:,None]}
        exceed={key:np.array([[1-a.cdf(b) for b in bounds] for a,bounds in zip(parents,grid)]) for key,grid in qbounds.items()}
        ar=np.empty(n);rng0=np.random.default_rng(SEED+h)
        ar[0]=rng0.normal()
        for i in range(1,n):ar[i]=.93*ar[i-1]+np.sqrt(1-.93**2)*rng0.normal()
        for i,row in enumerate(frame.itertuples(index=False)):
            parent=parents[i];rng=np.random.default_rng(SEED+531*h+i)
            snapshot=pd.Timestamp(row.day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value
            tr=np.flatnonzero((mature<snapshot)&(issue<snapshot))[-126:]
            eligible=np.flatnonzero((known<snapshot)&donors.day.ge(FIRST).to_numpy())
            assert len(eligible)>=30 and (known[eligible]<snapshot).all()
            hist=donors.ret.to_numpy()[eligible];recent=hist[-126:]
            frequency=float(np.mean(hist>0));beta=float(((recent>0).sum()+10)/(len(recent)+20))
            active=len(tr)>=30
            cards={'parent':(parent,True,'unchanged protected parent'), 'v23_shape':(shapes[i],True,'exact protected V23 law'),
                'neutral_sign':(sign_projection(parent,.5)[0],True,'fixed sign mass'),
                'expanding_frequency':(sign_projection(parent,frequency)[0],True,'all fully matured 2025+ returns'),
                'rolling_frequency':(sign_projection(parent,float(np.mean(recent>0)))[0],True,'126 fully matured returns'),
                'beta_binomial_frequency':(sign_projection(parent,beta)[0],True,'Beta(10,10) with 126 matured returns'),
                'fixed_neutral_shrink':(sign_projection(parent,.8*p[i]+.1)[0],True,'fixed 20% probability shrinkage'),
                'fixed_frequency_shrink':(sign_projection(parent,.8*p[i]+.2*beta)[0],True,'fixed 20% causal-frequency shrinkage'),
                'v23_sign_mass':(sign_projection(parent,sp[i])[0],True,'V23 shape positive mass on selected parent conditional magnitudes')}
            nonoverlap=[];last=''
            for j in eligible:
                if donors.day.iloc[j]>last:
                    nonoverlap.append(j);last=donors.target_day.iloc[j]
            pp=float(((donors.ret.iloc[nonoverlap]>0).sum()+10)/(len(nonoverlap)+20))
            cards['nonoverlap_beta_frequency']=(sign_projection(parent,pp)[0],True,'one chronological disjoint phase; Beta(10,10)')
            fitted_models={};adjusted=p[i];conditional=p[i]
            if active:
                for mode in ['intercept','slope']:
                    fitted_models[mode]=logistic_fit(p[tr],y[tr]>0,mode)
                    value=logistic_predict(fitted_models[mode],p[i])
                    if mode=='intercept':adjusted=value
                    cards['calibration_'+mode]=(sign_projection(parent,value)[0],True,'past-only penalized logistic identity deviation')
                    fitted.append(dict(horizon=h,day=row.day,model='calibration_'+mode,n=len(tr),last_mature_ns=int(mature[tr].max()),
                        beta=fitted_models[mode]['beta'].tolist(),intercept=float(fitted_models[mode]['beta'][0]),
                        probability_slope=float(1+(fitted_models[mode]['beta'][1] if mode=='slope' else 0))))
                model=logistic_fit(p[tr],y[tr]>0,'slope',xx[tr])
                conditional=logistic_predict(model,p[i],xx[i])
                cards['conditional_calibration']=(sign_projection(parent,conditional)[0],True,'six recorded domestic conditional inputs')
                shift=logit(np.clip(sp,EPS,1-EPS))-logit(np.clip(p,EPS,1-EPS))
                model_shape=logistic_fit(p[tr],y[tr]>0,'intercept',shift[tr,None])
                learned_shape=logistic_predict(model_shape,p[i],np.array([shift[i]]))
                cards['shape_feature_calibration']=(sign_projection(parent,learned_shape)[0],True,'one date-specific shape correction input')
                delta=float(np.mean(sp[tr]-p[tr]))
                cards['constant_past_shape_correction']=(sign_projection(parent,float(np.clip(p[i]+delta,EPS,1-EPS)))[0],True,'correction average from fully matured past forecasts')
                sampled=float((sp-p)[tr[rng.integers(len(tr))]])
                cards['random_past_shape_correction']=(sign_projection(parent,float(np.clip(p[i]+sampled,EPS,1-EPS)))[0],True,'eligible random correction control')
                amp=float(np.sqrt(np.mean((sp[tr]-p[tr])**2)))
                cards['persistent_random_correction']=(sign_projection(parent,float(np.clip(p[i]+ar[i]*amp,EPS,1-EPS)))[0],True,'fixed seeded AR(1) random control')
                error=float(np.mean((y[tr]>0)-p[tr]))
                cards['mature_error_bias']=(sign_projection(parent,float(np.clip(p[i]+.5*error,EPS,1-EPS)))[0],True,'half past mean probability error')
                boots=[]
                for weights in block_weights(len(tr),h,rng):
                    model0=logistic_fit(p[tr],y[tr]>0,'slope',w=weights)
                    boots.append(logistic_predict(model0,p[i]))
                value=float(np.mean(boots));sd=float(np.std(boots,ddof=1))
                share=min(.5,sd/(.05+sd))
                cards['parameter_averaged_probability']=(sign_projection(parent,value)[0],True,'exact 32-parameter-law mixture represented by its mean sign mass')
                cards['uncertainty_frequency_shrink']=(sign_projection(parent,(1-share)*value+share*beta)[0],True,'fixed uncertainty rule; no fitted gate')
                cards['fixed_parameter_frequency_shrink']=(sign_projection(parent,.75*value+.25*beta)[0],True,'same frequency reference at fixed 25% mass')
                uncertainty.append(dict(horizon=h,day=row.day,parameter_sd=sd,mean_parameter_probability=value,mixture_share=share,
                    p10=float(np.quantile(boots,.1)),p90=float(np.quantile(boots,.9)),draws=32,bootstrap_probabilities=boots))
            else:
                for name in ['calibration_intercept','calibration_slope','conditional_calibration','shape_feature_calibration','constant_past_shape_correction',
                    'random_past_shape_correction','persistent_random_correction','mature_error_bias','parameter_averaged_probability','uncertainty_frequency_shrink','fixed_parameter_frequency_shrink']:
                    cards[name]=(parent,False,'unchanged fallback: fewer than 30 matured parent forecasts')
            cards['delayed_shape_correction']=(sign_projection(parent,delayed_probability(p,sp,i))[0],i>=5,
                'five earlier issue dates; only known probabilities' if i>=5 else 'unchanged fallback: fewer than five earlier issue dates')
            # Twelve shape mechanisms. Each donor is a completed historical outcome.
            base=Law.build(hist);z=np.log1p(hist)
            denom=(donors.raw_daily_sigma.to_numpy()[eligible]*np.sqrt(h)).clip(.001)
            valid=np.isfinite(denom)
            # A small linear unit keeps normalized arithmetic returns inside R>-1.
            # The mean/variance affine map cancels this arbitrary unit exactly.
            normlaw=Law.build(hist[valid]/denom[valid]*.01)
            symmetric=Law.build(np.expm1(np.r_[z-np.median(z),-(z-np.median(z))]))
            grid=(np.arange(257)+.5)/257
            libraries={'expanding':base,'rolling':Law.build(recent),'volatility_normalized':normlaw,'symmetric':symmetric,
                'gaussian':Law.build(np.expm1(norm.ppf(grid)*.1)),
                'student_t':Law.build(np.expm1(student_t.ppf(grid,6)*.1)),
                'random_donors':Law.build(hist[rng.choice(len(hist),min(85,len(hist)),replace=False)])}
            libraries['chronological_residual']=Law.build(np.expm1((np.log1p(y[tr])-np.log1p(mids[tr]))/np.maximum(ds[tr],.003)*.1)) if active else base
            conditions={'volatility':'trailing_vol','trend':None,'position':'FII_index_futures_d21','breadth':'allEQ_advance'}
            for name,field in conditions.items():
                values=donors.mom21.to_numpy() if field is None else donors[field].to_numpy()
                current=float(state.prior_ret21.iloc[i]) if field is None else float(state[field].iloc[i])
                if field is None:
                    # Observable recent trend, never the future donor return, determines matching.
                    current=float(values[np.flatnonzero(donors.day.to_numpy()==row.day)[0]])
                eligible_values=values[eligible];ok=np.isfinite(eligible_values)
                cut=float(np.nanmedian(eligible_values)) if ok.any() else 0.
                chosen=ok&((eligible_values>cut)==(current>cut)) if np.isfinite(current) else np.zeros(len(eligible),bool)
                libraries['state_'+name]=mix([base,Law.build(hist[chosen])],[.65,.35]) if chosen.sum()>=30 else base
            assert len(libraries)==12
            for name,donor in libraries.items():
                for mapping in ['median_idr','mean_variance']:
                    law=shape_map(donor,parent,mapping)
                    cards['shape_'+name+'_'+mapping]=(law,True,'fully matured donor library; '+mapping)
                    if mapping=='median_idr':
                        pm,ps,_=logshape(parent);lm,ls,_=logshape(law)
                        assert abs(pm-lm)<2e-10 and abs(ps-ls)<2e-10,(h,row.day,name,pm,lm,ps,ls)
                    else:
                        np.testing.assert_allclose(law.moments(),parent.moments(),atol=2e-10,rtol=0)
            # Median centering before the affine median/IDR map is an algebraic control.
            centered=Law.build(np.expm1(z-np.median(z)))
            np.testing.assert_allclose(shape_map(centered,parent).quantiles(grid),shape_map(base,parent).quantiles(grid),atol=2e-12,rtol=0)
            local_sigma=max(.001,float(risk.pred_vol.iloc[i])*np.sqrt(h/252))
            normal_hist=np.expm1(np.clip(z[valid]/denom[valid]*local_sigma,-5,2.5))
            for sign_name,desired in [('intercept',adjusted),('shape',sp[i]),('historical',beta)]:
                for mag_name,values in [('historical',recent),('risk_scaled',normal_hist)]:
                    pos=values[values>0];neg=values[values<0]
                    law=Law.build(np.r_[pos,neg],np.r_[np.full(len(pos),desired/len(pos)),np.full(len(neg),(1-desired)/len(neg))]) if len(pos) and len(neg) else parent
                    cards['signmag_'+sign_name+'_'+mag_name]=(law,True,'zero mass absent; separate eligible magnitude laws')
            tilt,status=mean_preserving_sign(parent,adjusted)
            cards['minimum_distortion_sign_mean']=(tilt,active,status)
            constraints.append(dict(horizon=h,day=row.day,status=status,target_probability=adjusted,achieved_probability=tilt.positive(),
                mean_change=tilt.moments()[0]-parent.moments()[0]))
            cards['half_intercept_corrected_law']=(mix([parent,cards['calibration_intercept'][0]],[.5,.5]),active,'fixed 50% law mixture')
            location=float(np.clip(.35*np.mean(y[tr]-prior_means[tr]),-.01,.01)) if active else 0.
            cards['location_error_correction']=(Law.build(parent.atoms+location,parent.weights),active,'chronological arithmetic location shift')
            for style,bounds in qbounds.items():
                probabilities=exceed[style][i].copy()
                for j in range(7):
                    event=y[tr]>bounds[tr,j]
                    if active and min(event.sum(),len(event)-event.sum())>=10:
                        model=logistic_fit(exceed[style][tr,j],event,'intercept')
                        probabilities[j]=logistic_predict(model,probabilities[j])
                probabilities=decreasing(np.clip(probabilities,EPS,1-EPS))
                for pts in [1,4]:
                    law=threshold_law(parent,hist,bounds[i],probabilities,pts)
                    cards[f'threshold_{style}_{pts}point_bins']=(law,active,'PAVA ordered tails; explicit finite within-bin interpolation and matured-history support caps')
                for j in range(7):
                    thresholds.append(dict(horizon=h,day=row.day,style=style,threshold=float(bounds[i,j]),parent_probability=exceed[style][i,j],
                        calibrated_probability=probabilities[j],event=bool(y[i]>bounds[i,j]),parent_brier=(exceed[style][i,j]-(y[i]>bounds[i,j]))**2,
                        brier=(probabilities[j]-(y[i]>bounds[i,j]))**2))
            training.append(dict(horizon=h,day=row.day,issue_ns=int(issue[i]),snapshot_ns=int(snapshot),training_case_indices=tr.tolist(),
                training_days=frame.day.iloc[tr].to_list(),latest_training_maturity=int(mature[tr].max()) if len(tr) else None,
                eligible_donor_rows=donors.row.iloc[eligible].to_list(),latest_donor_maturity=int(known[eligible].max()),fitting_active=active))
            for name,(law,on,method) in cards.items():
                rows.append(dict(horizon=h,day=row.day,target=row.target,cohort=row.cohort,reference=row.reference,clock='native_0910',
                    issue_ns=int(row.issue_ns),mature_ns=int(row.mature_ns),model=name,active=bool(on),fit_n=len(tr),donor_n=len(eligible),
                    law=len(laws),construction=method,**score(law,row.actual,h),**descriptive(law)))
                laws.append(law)
        print('V24 registered mechanisms completed:',h,'sessions;',len(rows),'laws',flush=True)
    write('probability-cases.csv.gz',pd.DataFrame(rows));store('probability-laws.npz',laws)
    write('calibration-fit-parameters.csv.gz',pd.DataFrame(fitted));write('threshold-cases.csv.gz',pd.DataFrame(thresholds))
    write('constraint-feasibility.csv',pd.DataFrame(constraints));write('parameter-mixture-uncertainty.csv.gz',pd.DataFrame(uncertainty))
    with gzip.open(OUT/'training-receipts.jsonl.gz','wt',encoding='utf-8') as f:
        f.writelines(json.dumps(r)+'\n' for r in training)
    # The equal-average full-sample correction is explicitly a hindsight diagnostic.
    z=pd.DataFrame(rows);diagnostics=[]
    for h in HORIZONS:
        q=z[z.horizon.eq(h)];a=q[q.model.eq('parent')].set_index('day');b=q[q.model.eq('v23_shape')].set_index('day').reindex(a.index)
        shift=float((b.p-a.p).mean());p0=np.clip(a.p+shift,EPS,1-EPS)
        diagnostics.append(dict(horizon=h,model='hindsight_equal_average_shape_shift',operational=False,n=len(a),
            average_shift=shift,brier=float(np.mean((p0-a.actual.gt(0))**2)),reason='Uses evaluation-wide average correction; never enters an operational candidate'))
    write('hindsight-diagnostics.csv',pd.DataFrame(diagnostics))
    print('Saved all V24 exact laws, chronological fit receipts and diagnostic-only hindsight controls.',flush=True)

if __name__=='__main__':
    main()
