"""Read-only exact weekly correction replay, independent of research writers."""
import gzip
from .common import *
from research.nifty_forecast_v23.laws import Law,metrics
from research.nifty_forecast_v17.weekly import evaluate

HOME=OUT/'pipeline/weekly'
HOME.mkdir(parents=True,exist_ok=True)

def save_local(name,value):save('pipeline/weekly/'+name,value)
def write_local(name,f):write('pipeline/weekly/'+name,f)
def store(name,laws):
    a=[np.asarray(x,float) for x,w in laws];w=[np.asarray(w,float) for x,w in laws]
    np.savez_compressed(HOME/name,atoms=np.concatenate(a),weights=np.concatenate(w),offsets=np.r_[0,np.cumsum([len(v) for v in a])])

def casebook(version,cases,archive,select):
    root=root_for(version);f=pd.read_csv(root/cases);f=f.loc[select(f)].copy()
    with np.load(root/archive) as z:a,w,o=[z[k] for k in ['atoms','weights','offsets']]
    return f,{(r.horizon,r.day,r.model):(a[o[int(r.law)]:o[int(r.law)+1]],w[o[int(r.law)]:o[int(r.law)+1]]) for r in f.itertuples()}

def v20_replay():
    from research.nifty_forecast_v18.forecast import build_clock,field_matrix,available,fit_shift,COUNT,FUND
    from research.nifty_forecast_v20.native import native_books,magnitude,training_delta
    from research.nifty_forecast_v20.modeling import timed,matrix
    from research.nifty_forecast_v20.panel import CORPORATE
    h=5;arc=native_books();root=root_for(20)
    want,book=casebook(20,'native-mechanism-cases.csv.gz','native-mechanism-laws.npz',lambda f:f.horizon.eq(5)&f.model.isin(['v18_corporate_native','omit_latest_21_training_origins','price_reaction']))
    index=want.set_index(['day','model']);f,y=build_clock('preauction_0855',5)
    d=y.index.to_numpy();cut=f.decision.str[:10].to_numpy();r=y.original5.to_numpy(float);end=y.end_original5.fillna('9999-12-31').to_numpy()
    ey=np.full(len(y),np.nan);ids=np.flatnonzero(y.cohort_5.notna())
    for i in ids:
        a,w=arc[5,d[i],'V14_exact'];ey[i]=r[i]-np.log1p(w@a)
    x=field_matrix(f,COUNT+FUND);rows=[];laws=[];states=[];rebuilt={}
    p=pd.read_csv(root/'asof-features.csv.gz');ff=p[p.cutoff.eq('preauction_0855')].set_index('day')
    yy=pd.read_csv(root/'multi-horizon-targets.csv').set_index('day').reindex(ff.index)
    ends=yy.end_0_5.fillna('9999-12-31').to_numpy();cc=ff.decision.str[:10].to_numpy();rr=yy.return_0_5.to_numpy(float)
    dates=ff.index.to_numpy();error=np.full(len(ff),np.nan)
    for i in np.flatnonzero(yy.cohort_5.notna()):
        a,w=arc[5,dates[i],'V14_exact'];error[i]=rr[i]-np.log1p(w@a)
    zc=matrix(ff,COUNT+FUND);zp=matrix(ff,CORPORATE['price_reaction'])
    for i in ids:
        a,w=arc[5,d[i],'V14_exact'];t=available(d,end,i,r,cut)
        delta,fit,tr=fit_shift(x,ey,i,t,limit=.012)
        corp=((1+a)*np.exp(delta)-1,w)
        notes=dict(training_days=d[tr].tolist(),last_mature=str(max(end[tr])) if len(tr) else None,delta=delta,parameters=fit.receipt(COUNT+FUND) if fit else None)
        j=ff.index.get_loc(d[i]);past=timed(ends,cc,j,error)
        tp=past[np.isfinite(zc[past]).any(axis=1)];te=tp[:-21] if len(tp)>21 else tp[:0]
        omitted,om=training_delta(zc,error,j,te,.009)
        trp=past[np.isfinite(zp[past]).any(axis=1)];react,pr=training_delta(zp,error,j,trp,.009)
        variants={'v18_corporate_native':corp,'omit_latest_21_training_origins':magnitude(a,w,omitted),'price_reaction':magnitude(a,w,react)}
        for n,(atoms,weights) in variants.items():
            wanted=book[5,d[i],n];np.testing.assert_allclose(atoms,wanted[0],atol=4e-12,rtol=0);np.testing.assert_allclose(weights,wanted[1],atol=2e-12,rtol=0)
            sc=evaluate(atoms,weights,np.expm1(r[i]));old=index.loc[d[i],n]
            for metric in ['p','mean','brier','crps']:assert abs(sc[metric]-old[metric])<2e-10
            rows.append(dict(horizon=5,day=d[i],model=n,target=end[i],law=len(laws),max_atom_error=float(abs(atoms-wanted[0]).max()),**sc))
            laws.append((atoms,weights));rebuilt[d[i],n]=(atoms,weights)
        states.append(dict(day=d[i],corporate=notes,omit_latest21=dict(training_days=dates[te].tolist(),delta=omitted,parameters=om.receipt(COUNT+FUND) if om else None),price_reaction=dict(training_days=dates[trp].tolist(),delta=react,parameters=pr.receipt(CORPORATE['price_reaction']) if pr else None)))
    write_local('v18-v20-replay.csv.gz',pd.DataFrame(rows));store('v18-v20-laws.npz',laws)
    save_local('v18-v20-fitted-states.json',states)
    print('Weekly V18 and V20 exact refits:',len(rows),'laws',flush=True)
    return rebuilt

def v21_proxy_replay(base):
    from research.nifty_forecast_v21.joint import component_horizon
    from research.nifty_forecast_v20.modeling import fit_slope
    home=root_for(21)
    with np.load(home/'component-panel.npz') as z:p=dict(z.items())
    with np.load(home/'equity-forecast-laws.npz') as z:forecast=dict(z.items())
    refs=pd.read_csv(home/'protected-return-cases.csv.gz');sample=pd.read_csv(home/'daily-index-reconstruction.csv')
    with np.load(home/'tracking-factors.npz') as z:weights=z['sector_weights']
    result=component_horizon(p,forecast,sample,5,refs,weights)
    proxy=result[-2][:,:-1];dates=result[1].day.to_numpy()
    original=refs[refs.horizon.eq(5)&refs.cutoff.eq('native_0910')&refs.model.eq('price_reaction')].set_index('day').reindex(dates)
    truth=original.actual.to_numpy();error=truth-original['mean'].to_numpy();ends=original.target_end.to_numpy()
    wanted,book=casebook(21,'index-forecast-cases.csv.gz','index-forecast-laws.npz',lambda f:f.horizon.eq(5)&f.cutoff.eq('native_0910')&f.model.eq('anchor_asymmetry'))
    rows=[];laws=[];fits=[];generated={}
    for i,d in enumerate(dates):
        t=np.flatnonzero((ends<d)&(np.arange(len(dates))<i))[-140:]
        amount=0.;model=None
        if len(t)>=45:
            raw,model=fit_slope(proxy[t],np.sign(error[t]),proxy[i],150)
            amount=float(np.clip(.55*raw,-.15,.15))
        a,w=base[d,'price_reaction'];mean=float(w@a)
        new=np.clip(mean+(a-mean)*(1+amount*np.sign(a-mean)),-.88,1.9)
        q=book[5,d,'anchor_asymmetry'];np.testing.assert_allclose(new,q[0],atol=4e-12,rtol=0);np.testing.assert_allclose(w,q[1],atol=2e-12,rtol=0)
        rows.append(dict(day=d,horizon=5,model='anchor_asymmetry',target=ends[i],law=len(laws),max_atom_error=float(abs(new-q[0]).max()),**evaluate(new,w,truth[i])))
        laws.append((new,w));generated[d]=(new,w)
        fits.append(dict(day=d,training_days=dates[t].tolist(),last_mature=str(max(ends[t])) if len(t) else None,asymmetry=amount,query=proxy[i].tolist(),parameters=model.receipt(['pooled_weighted_location','sector_location','pool_factor','stock_minus_factor','stock_location_dispersion','joint_index_dispersion','event_reaction']) if model else None))
    write_local('v21-asymmetry-replay.csv.gz',pd.DataFrame(rows));store('v21-asymmetry-laws.npz',laws)
    save_local('v21-asymmetry-fitted-states.json',fits)
    write_local('v21-proxy-features.csv',pd.DataFrame(proxy,columns=['pooled_weighted_location','sector_location','pool_factor','stock_minus_factor','stock_location_dispersion','joint_index_dispersion','event_reaction']).assign(day=dates))
    print('Weekly V21 exact proxy generation and refit:',len(rows),'laws',flush=True)
    return generated

def v22_replay(base,v21):
    from research.nifty_forecast_v22.india import domestic_inputs,residual_variants,DOMESTIC,OFFSHORE,target_block,weighted_quantile
    home=root_for(22);states=pd.read_csv(home/'international-feature-panel.csv.gz');t=target_block(states,5)
    d=t[t.cohort.notna()].set_index('day').sort_index();days=d.index.to_numpy()
    cases,book=casebook(22,'protected-india-return-cases.csv.gz','protected-india-return-laws.npz',lambda f:f.horizon.eq(5)&f.cutoff.eq('native_0910')&f.model.isin(['anchor_asymmetry','omit_latest_21_training_origins']))
    refs={k:g.set_index('day').reindex(days) for k,g in cases.groupby('model')}
    inf={}
    for k,p in refs.items():
        vals=[weighted_quantile(*book[5,day,k],[.1,.9]) for day in days];u=np.asarray(vals)
        inf[k]=np.column_stack([p.actual,p['mean'],p.mae,(u[:,1]-u[:,0])/2.5631,p.p])
    features=domestic_inputs(5).reindex(days);dom=features[list(DOMESTIC)].to_numpy(float);off=features[list(OFFSHORE)].to_numpy(float)
    ext=d[['global5','relative5','cross_dispersion','synchronization','global_vix','local_innovation5']].to_numpy(float)
    transfer=pd.read_csv(home/'india-transfer-input-cases.csv.gz');tr=transfer[transfer.horizon.eq(5)]
    pp=tr.pivot(index='day',columns='model',values='p').reindex(days);vv=tr.pivot(index='day',columns='model',values='rv_forecast').reindex(days)
    ext=np.column_stack([ext,pp.loco_transfer,pp.loro_transfer,vv.loco_transfer]);sigma=d.raw_daily_sigma.to_numpy()*np.sqrt(5)
    issue=d.issue_ns.to_numpy('int64');mature=d.mature_ns.to_numpy('int64')
    selected=['parent_location_domestic_only','secondary_location_domestic_only','secondary_location_beyond_gift']
    want,reference=casebook(22,'india-forecast-cases.csv.gz','india-forecast-laws.npz',lambda f:f.horizon.eq(5)&f.cutoff.eq('native_0910')&f.model.isin(selected))
    rows=[];laws=[];generated={}
    for i,day in enumerate(days):
        ix=np.flatnonzero((mature<issue[i])&(issue<issue[i]))[-140:]
        for parent,prefix,law in [('anchor_asymmetry','parent_',v21[day]),('omit_latest_21_training_origins','secondary_',base[day,'omit_latest_21_training_origins'])]:
            changes=residual_variants(law,inf[parent],(dom,ext,off),sigma,ix,days,dict(ix=i))
            for method in ['location_domestic_only','location_beyond_gift']:
                name=prefix+method
                if name not in selected:continue
                a,w=changes.get(method,law);q=reference[5,day,name]
                np.testing.assert_allclose(a,q[0],atol=8e-12,rtol=0);np.testing.assert_allclose(w/w.sum(),q[1],atol=3e-12,rtol=0)
                rows.append(dict(horizon=5,day=day,target=d.target_day.iloc[i],model=name,law=len(laws),training_rows=len(ix),latest_mature_ns=int(mature[ix].max()) if len(ix) else None,max_atom_error=float(abs(a-q[0]).max()),**evaluate(a,w,float(d.ret.iloc[i]))))
                laws.append((a,w));generated[day,name]=(a,w)
    write_local('v22-domestic-replay.csv.gz',pd.DataFrame(rows));store('v22-domestic-laws.npz',laws)
    save_local('v22-domestic-state-recipe.json',dict(source=str((home/'india-forecast-cases.csv.gz').relative_to(ROOT)),fields=list(DOMESTIC),code_sha256=sha(ROOT/'research/nifty_forecast_v22/india.py'),training='Last140 fully matured original matched cases; minimum45; exact ridge_prediction/residual_variants pure functions.',inputs_sha256=sha(home/'international-feature-panel.csv.gz')))
    print('Weekly V22 exact residual refits:',len(rows),'laws',flush=True)
    return generated

def v23_replay(v18,v22):
    from research.nifty_forecast_v23.forecast import asof_features,past_rows,residuals,MIN
    from research.nifty_forecast_v23.laws import logshape
    f=pd.read_csv(V24/'benchmark-cases.csv.gz');g=f[f.horizon.eq(5)&f.model.eq('V23/component_location_only')].sort_values('day')
    raw=np.load(V24/'benchmark-laws.npz');atoms,weights,offsets=[raw[k] for k in ['atoms','weights','offsets']]
    old=pd.read_csv(V24/'benchmark-cases.csv.gz');worst=old[old.horizon.eq(5)&old.model.eq('V23/residual_worst_environment')].set_index('day')
    days=g.day.to_numpy();mature=g.mature_ns.to_numpy('int64');issue=g.issue_ns.to_numpy('int64');x=asof_features(days,'native_0910')
    parents=[Law.build(*v22[d,'parent_location_domestic_only']) for d in days]
    mid=np.array([p.quantiles(.5) for p in parents]);ns=np.array([logshape(p)[1] for p in parents]).clip(.003);truth=g.actual.to_numpy()
    rows=[];laws=[];fits=[]
    for i,r in enumerate(g.itertuples()):
        parent=parents[i];donor=Law.build(*v18[r.day,'v18_corporate_native'])
        p0,_,_=logshape(parent);p1,_,_=logshape(donor)
        location=p0+.4*np.clip(p1-p0,-.03,.03);component=parent.transform(location=location)
        prior=past_rows(mature,issue,int(issue[i]));law=parent
        if len(prior)>=MIN:
            functions,_=residuals(x,days,mature,prior,i,mid,truth,ns,5,np.random.default_rng(20261126+171*i+55+len('native_0910')))
            value,coefficient=functions['residual_worst_environment'];gap=float(np.clip(.5*ns[i]*value,-.017,.017))
            law=parent.transform(location=np.log1p(parent.quantiles(.5))+gap)
            fits.append(dict(day=r.day,training_indices=prior.tolist(),coefficient=coefficient.tolist(),gap=gap,last_mature_ns=int(mature[prior].max())))
        for name,new,k in [('component_location_only',component,int(r.law)),('residual_worst_environment',law,int(worst.loc[r.day,'law']))]:
            q=Law.build(atoms[offsets[k]:offsets[k+1]],weights[offsets[k]:offsets[k+1]])
            np.testing.assert_allclose(new.atoms,q.atoms,atol=8e-12,rtol=0);np.testing.assert_allclose(new.weights,q.weights,atol=3e-12,rtol=0)
            rows.append(dict(day=r.day,horizon=5,target=r.target,model=name,law=len(laws),max_atom_error=float(abs(new.atoms-q.atoms).max()),**metrics(new,r.actual,5)))
            laws.append((new.atoms,new.weights))
    write_local('v23-weekly-replay.csv.gz',pd.DataFrame(rows));store('v23-weekly-laws.npz',laws);save_local('v23-weekly-fitted-states.json',fits)
    print('Weekly V23 exact location and worst-environment refits:',len(rows),'laws',flush=True)

def main():
    start=now();a=v20_replay();b=v21_proxy_replay(a);c=v22_replay(a,b);v23_replay(a,c)
    save_local('historical-replay.json',dict(status='VERIFIED',started_at_utc=start,finished_at_utc=now(),laws=265*(3+1+3+2),horizon=5,
        chain='V14 atoms -> V18 corporate/V20 omitted training and price reactions -> V21 constituent-proxy asymmetry -> V22 domestic and offshore residuals -> V23 location and worst-environment law',
        writers='V25 only; original functions used only when pure/read-only',genuine_issues=0))

if __name__=='__main__':main()
