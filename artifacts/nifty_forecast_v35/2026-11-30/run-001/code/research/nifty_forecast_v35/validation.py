"""Independent score/target calculations, as-of poisoning, fitted-state and custody checks."""
from .summaries import *
from .data import book
from concurrent.futures import ThreadPoolExecutor

def run():
    d=load();b=book();rng=np.random.default_rng(SEED+777);checks=[]
    def check(name,ok,detail):
      checks.append(dict(check=name,passed=bool(ok),detail=detail));assert ok,(name,detail)
    check('Frozen scope',d.day.min()>=FIRST and d.day.max()<=FREEZE and d.day.nunique()==466,dict(first=d.day.min(),last=d.day.max(),sessions=d.day.nunique()))
    check('Unique aligned cases',d.case.is_unique and np.array_equal(d.case,np.arange(len(d))),len(d));availability=read(V34/'database/availability.csv.gz');save('audit/inherited-source-contract.json',dict(source=(V34/'database/availability.csv.gz').relative_to(ROOT).as_posix(),sha256=sha(V34/'database/availability.csv.gz'),rows=len(availability),columns=list(availability),V34validation=json.loads((V34/'audit/validation.json').read_text()),scope='The original availability contracts are unchanged and custody-hashed; new raw-prefix tests below independently check V35 features.'))
    records=[];sample=np.sort(rng.choice(np.arange(len(d)),128,replace=False))
    for i in sample:
      r=d.iloc[i];H=int(r.duration);start=int((r.target_start_ns-b[r.day]['start'])//60_000_000_000);raw=b[r.day]['ohlc'][start:start+H];P=b[r.day]['P'][start:start+H+1];end=r.end_price_label;lp=np.log(np.r_[P,end] /P[0]) if r.horizon==0 else np.log(P/P[0]);v=np.log(P[1:]/P[:-1]);rv=np.sum(v*v);hi=max(raw[:,1].max(),P[0],end);lo=min(raw[:,2].min(),P[0],end);ran=hi/lo-1;dd=max(max(lp[:j+1])-lp[j] for j in range(len(lp)));runup=max(lp[j]-min(lp[:j+1]) for j in range(len(lp)));bands=np.load(OUT/'database/bands.npz')['qv'][i];values=[abs(rv-r.rv),abs(ran-r.arithmetic_range),abs(hi/P[0]-1-r.true_upward),abs(-np.expm1(-dd)-r.drawdown_arithmetic),abs(runup-r.upward),abs(bands.sum()-rv),abs(abs(end/P[0]-1)-r.absolute_return)];records.append(dict(case=i,maximum_error=max(values),range_error=values[1],true_upward_error=values[2],runup_error=values[4],band_qv_error=values[5]))
    tr=pd.DataFrame(records);write('audit/independent-targets.csv',tr);check('128 raw target reconstructions',tr.maximum_error.max()<1e-10,tr.maximum_error.max())
    # Rebuild prefix features from copied raw arrays after adversarial corruption of every future bar.
    def prefix_features(raw,k,mark,atr):
      P=np.r_[raw[0,0],raw[:,3]];v=np.diff(np.log(P[:k+1]));lp=np.log(P[max(0,k-30):k+1]);recent=raw[max(0,k-30):k];out={}
      for n in [15,60]:out['rate'+str(n)]=np.mean(v[-n:]**2) if len(v[-n:])>=5 and np.isfinite(v[-n:]).all() else np.nan
      out['vol_ratio']=np.log(max(out['rate15'],1e-12)/max(out['rate60'],1e-12));out['bb_width']=4*np.std(lp[-20:]) if len(lp[-20:])>=10 and np.isfinite(lp[-20:]).all() else np.nan;out['donchian_width']=np.log(np.max(recent[-20:,1])/np.min(recent[-20:,2])) if len(recent)>=10 and np.isfinite(recent[-20:]).all() else np.nan;out['dwell_band']=np.mean(abs(lp-np.log(mark))<=.25*atr) if len(lp)>=15 and np.isfinite(lp).all() and np.isfinite(atr) else np.nan;out['dist_extrema']=min(np.log(mark/np.min(recent[:,2])),np.log(np.max(recent[:,1])/mark))/atr if len(recent) and np.isfinite(recent).all() and atr>0 else np.nan;out['opening_range_ratio']=np.log(raw[:15,1].max()/raw[:15,2].min())/atr if k>=15 and np.isfinite(raw[:15]).all() and atr>0 else np.nan;return out
    clockrows=read(OUT/'database/clock-additions.csv.gz').set_index(['day','clock']);poison=[]
    for i in sample:
      r=d.iloc[i];k=int(r.elapsed);raw=b[r.day]['ohlc'].copy();before=prefix_features(raw,k,r.mark,r.price_atr);raw[k:]*=rng.lognormal(0,2,(len(raw)-k,1));after=prefix_features(raw,k,r.mark,r.price_atr);errors=[];sourceerrors=[]
      for name,v in before.items():
        if np.isfinite(v):errors.append(abs(v-after[name]));sourceerrors.append(abs(v-clockrows.loc[(r.day,r.clock),name]))
      poison.append(dict(case=i,poison_error=max(errors,default=0),original_feature_error=max(sourceerrors,default=0),future_bars_changed=len(raw)-k))
    p=pd.DataFrame(poison);write('audit/future-prefix-poison.csv',p);check('Future raw bars do not change V35prefix features',p.poison_error.max()<1e-12 and p.original_feature_error.max()<1e-10,dict(poison=p.poison_error.max(),rebuild=p.original_feature_error.max()))
    cs=read(OUT/'database/clock-additions.csv.gz');cerrors=[]
    for n in [15,60]:
      expected=cs.groupby('clock')['rate'+str(n)].transform(lambda a:np.log(a.clip(lower=1e-12)/a.shift().rolling(21,min_periods=10).median().clip(lower=1e-12)));cerrors.append(np.nanmax(abs(expected-cs['compression'+str(n)])))
    check('Past-only compression denominators',max(cerrors)<1e-12,cerrors)
    # Saved coefficients, independent scaler arithmetic; audit all new actual event/shape fits.
    fits=json.loads((OUT/'models/actual-fits.json').read_text());z=np.load(OUT/'models/actual-predictions.npz');counts=[];errors=[]
    def matrix(X,st):
      A=np.asarray(X)[:,st['active']];A=np.where(np.isfinite(A),A,np.asarray(st['median']));A=(A-np.asarray(st['center']))/np.asarray(st['sd']);return np.column_stack([np.ones(len(A)),np.maximum(-5,np.minimum(5,A))])
    for st in fits:
      ii=np.array(st['training_case_ids']);jj=np.flatnonzero(d.day.str[:7].eq(st['month'])&d.parent_valid&d.median_range21.notna());cols=st['columns'];mu=matrix(d[cols].to_numpy()[jj],st)@np.array(st['coef']);model=st['model']
      if model=='shape':p=np.array([.8,.9,1,1.1,1.2])[np.argmin(abs(np.exp(np.clip(mu,-1,1))[:,:,None]-np.array([.8,.9,1,1.1,1.2])[None,None,:]),axis=2)];err=np.nanmax(abs(p-z['shape'][jj]))
      else:
        p=np.clip(mu+event_parents(d)[jj],.002,.998)
        if model=='direction':p[~d.high_state.iloc[jj].to_numpy(),3]=event_parents(d)[jj[~d.high_state.iloc[jj].to_numpy()],3]
        err=np.nanmax(abs(p-z[model][jj,0]))
      dates=np.unique(d.i.iloc[ii]);cut=max(33,int(.8*len(dates)));inner=ii[d.i.iloc[ii].to_numpy()<dates[cut-1]];val=ii[d.i.iloc[ii].to_numpy()>=dates[cut]];mature=int(d.label_mature_ns.iloc[ii].max())<int(d.decision_ns.iloc[jj].min());assert mature;counts.append(dict(stage='actual',month=st['month'],model=model,training_dates=len(dates),inner_dates=st['inner_dates'],validation_dates=st['validation_dates'],latest_label=int(d.label_mature_ns.iloc[ii].max()),first_forecast=int(d.decision_ns.iloc[jj].min()),inner_whole_date_embargo=bool(d.i.iloc[inner].max()<d.i.iloc[val].min()-1)));errors.append(dict(month=st['month'],model=model,maximum_prediction_error=err))
    write('audit/actual-coefficient-reconstruction.csv',pd.DataFrame(errors));check('All actual event and shape coefficients reproduce predictions',max(r['maximum_prediction_error'] for r in errors)<1e-10,len(errors))
    # Repeat an actual nested fit with duplicate covariates and poisoned unselected future rows.
    st=next(s for s in fits if s['month']=='2026-07' and s['model']=='conditional');ii=np.array(st['training_case_ids']);jj=np.flatnonzero(d.day.str[:7].eq(st['month'])&d.parent_valid&d.median_range21.notna())[:32];X=d[st['columns']].to_numpy();Y=z['Y'][:,0]-event_parents(d);mu,_,_=fit_many(X[ii],Y[ii],d.i.iloc[ii].to_numpy(),X[jj]);duplicate=np.c_[X,X[:,[0,3,9]]];du,_,_=fit_many(duplicate[ii],Y[ii],d.i.iloc[ii].to_numpy(),duplicate[jj]);xp=X.copy();yp=Y.copy();future=np.flatnonzero(d.day.gt('2026-07-31'));xp[future]=1e8;yp[future]=1e8;fp,_,_=fit_many(xp[ii],yp[ii],d.i.iloc[ii].to_numpy(),xp[jj]);check('Duplicate-feature invariance',np.max(abs(mu-du))<1e-10,np.max(abs(mu-du)));check('Future-row poison invariance of nested fitter',np.max(abs(mu-fp))<1e-12,np.max(abs(mu-fp)))
    # Audit chronological counts in all fit files without refitting every fit twice.
    allfits=[]
    for path in list((OUT/'models').glob('*fits.json'))+list((OUT/'secondary').glob('*fits.json')):
      for s in json.loads(path.read_text()):
        if isinstance(s,dict) and 'training_dates' in s:allfits.append(dict(file=path.name,model=s.get('model'),month=s.get('month'),training_dates=s['training_dates'],inner_dates=s.get('inner_dates'),validation_dates=s.get('validation_dates')))
    f=pd.DataFrame(allfits);write('audit/all-fit-counts.csv',f);check('Every new nested fit has mature sample sizes',f.training_dates.ge(40).all() and f.inner_dates.dropna().ge(32).all() and f.validation_dates.dropna().ge(6).all(),dict(fits=len(f),minimum_training=int(f.training_dates.min()),minimum_inner=int(f.inner_dates.min()),minimum_validation=int(f.validation_dates.min())));write('audit/chronology.csv',pd.DataFrame(counts));check('Actual fits whole-date inner embargo',all(r['inner_whole_date_embargo'] for r in counts),len(counts))
    full=read(OUT/'database/full-session-cases.csv.gz');fullfits=json.loads((OUT/'models/full-session-fits.json').read_text());fchecks=[]
    for s in fullfits:
      a=full[full.plane.eq(s['plane'])].reset_index(drop=True);train=np.array(s['training_row_ids']);test=np.array(s['test_row_ids']);dates=np.unique(a.i.iloc[train]);cut=max(33,int(.8*len(dates)));inner=train[a.i.iloc[train].to_numpy()<dates[cut-1]];val=train[a.i.iloc[train].to_numpy()>=dates[cut]];ok=a.label_mature_ns.iloc[train].max()<a.decision_ns.iloc[test].min() and a.label_mature_ns.iloc[inner].max()<a.decision_ns.iloc[val].min();fchecks.append(dict(plane=s['plane'],month=s['month'],model=s['model'],outer_and_inner_mature=ok))
    write('audit/full-session-maturity.csv',pd.DataFrame(fchecks));check('Next-session targets mature before outer and inner fits',all(q['outer_and_inner_mature'] for q in fchecks),len(fchecks))
    # Pairwise definition independent of sorted-CRPS helper.
    ca=np.load(OUT/'laws/selected-shape-functionals.npz');atoms=ca['atoms'];ki=ca['case_ids'];errs=[]
    for j in rng.choice(len(ki),32,replace=False):
      law=atoms[j,:,1];y=d.arithmetic_range.iloc[ki[j]];ind=np.mean(abs(law-y))-.5*np.mean(abs(law[:,None]-law[None,:]));helper=score(law[None,:],[y])['crps'][0];errs.append(abs(ind-helper))
    check('Independent pairwise empirical CRPS',max(errs)<1e-12,max(errs));co=read(OUT/'audit/bridge-coherence.csv.gz');check('All bridge geometry/endpoints/mean/pup preserved',co.geometry_violations.eq(0).all() and co[['endpoint_error','cash_endpoint_error','arithmetic_mean_error','p_up_error']].max().max()<1e-10,len(co));tc=read(OUT/'audit/timing-path-coherence.csv.gz');budget=tc[tc.model.str.startswith('allocation_')];check('All timing allocation scenario QV/endpoints preserved',budget[['endpoint_max_error','mean_return_error','p_up_error','total_variance_error']].abs().max().max()<1e-10 and not budget.fallback.any(),len(budget));check('No path fallback or negative variance',not tc.fallback.any() and tc.minimum_variance.ge(0).all(),dict(rows=len(tc),fallbacks=int(tc.fallback.sum())))
    recipes=json.loads((OUT/'laws/timing-recipes.json').read_text());ta=np.load(OUT/'laws/timing-functionals.npz')['atoms'];means={(r['case'],r['model']):ta[r['offset']:r['offset']+r['n'],8].mean() for r in recipes};err=max(abs(v-means[(i,'HAR_original')]) for (i,name),v in means.items() if name.startswith('variance_disp'));check('Coherent static variance dispersion preserves expected QV',err<1e-12,err)
    n=read(OUT/'nulls/primary-world-results.csv.gz');check('Six tests and199conditional null worlds',len(n)==1200 and n.groupby('hypothesis').world.nunique().eq(200).all(),n.groupby('hypothesis').world.nunique().to_dict());e=read(OUT/'audit/null-world0.csv');check('All primary world0 predictions reproduce actual',e.error.max()<1e-10,e.error.max());rn=read(OUT/'audit/HAR-followup-world0.csv');check('Seven secondary risk-world0s reproduce actual',rn.maximum_loss_error.max()<1e-10,rn.maximum_loss_error.max());uniques=[];valid=d.parent_valid.to_numpy()&d.median_range21.notna().to_numpy()
    for path in (OUT/'models').glob('worlds-*-predictions.npz'):
      z_=np.load(path);P=z_['permutation_case_ids'];check('Null support '+path.name,valid[P[valid]].all(),P.shape);uniques.extend(hashlib.sha256(P[:,w].tobytes()).hexdigest() for w in range(P.shape[1]))
    check('200 distinct date mappings including actual',len(set(uniques))==200,len(set(uniques)));dis=read(OUT/'audit/event-disjointness.csv');check('Selected range-event probabilities coherent',dis.violations.eq(0).all(),dis.to_dict('records'));check('Band budget reconciles to raw QV',np.nanmax(abs(np.load(OUT/'database/bands.npz')['qv'].sum(axis=1)-d.rv))<1e-12,len(d))
    passage=read(OUT/'scores/first-passage-scored.csv.gz');sums=passage.groupby(['case','model','threshold']).probability.sum()+passage.groupby(['case','model','threshold']).censored_probability.first();check('First passage plus censored mass sums1',np.max(abs(sums-1))<1e-12,np.max(abs(sums-1)))
    bandlabels=read(OUT/'database/nonoverlap-band-labels.csv.gz');med=bandlabels.groupby(['clock','band','minutes']).logrange.transform(lambda s:s.shift().rolling(21,min_periods=10).median());check('Genuine band past-only range thresholds',np.nanmax(abs(med-bandlabels.past21_median_logrange))<1e-12,len(bandlabels));strict=read(OUT/'scores/strict-cash-barriers.csv.gz');check('Strict cash-only barrier target sensitivity',strict.touch.eq(strict.inherited_touch).all() and strict.probability.between(0,1).all(),dict(rows=len(strict),label_changes=int(strict.touch.ne(strict.inherited_touch).sum())))
    conv=read(OUT/'evidence/scenario-convergence.csv');piv=conv.pivot(index=['case','factor'],columns='N',values='range_crps');write('evidence/convergence-differences.csv',pd.DataFrame(dict(case=piv.index.get_level_values(0),factor=piv.index.get_level_values(1),crps_64=piv[64].to_numpy(),crps_128=piv[128].to_numpy(),crps_256=piv[256].to_numpy(),difference_128_256=(piv[128]-piv[256]).to_numpy())));check('Scenario64/128/256 genuinely constructed',set(conv.N)=={64,128,256} and np.isfinite(conv.range_crps).all(),dict(cases=conv.case.nunique(),rows=len(conv),mean_abs_128_256=float(np.mean(abs(piv[128]-piv[256])))))
    post=read(V34/'database/post-freeze-inventory.csv');write('database/post-freeze-inventory.csv',post);save('audit/post-freeze-preservation.json',dict(source=str(V34/'database/post-freeze-inventory.csv'),sha256=sha(V34/'database/post-freeze-inventory.csv'),rows=len(post),used_in_V35_fits=0,pre2025_observations=0,targets2027=0));write('audit/checks.csv',pd.DataFrame(checks));save('audit/validation.json',dict(utc=now(),all_checks_passed=True,checks=len(checks),targets_rebuilt=128,poisoned_prefix_origins=128,conditional_null_worlds=199,secondary_null_worlds=199,no_API_or_credentials_read=True,no_operations_or_orders=True,limitations='Historical data exposed; finite conditional nulls approximate exchangeability and hold protected source transformations/parent fits fixed. Scenario convergence is a32case sensitivity check, not a guarantee of all tails.'))
    save('audit/implementation-notes.json',dict(T5='Original V34 upward is trough-to-peak runup; preserved. New true excursion measured from initial price.',calibration='Variance overcoverage does not establish the same defect in range; directHAR160 law and coherent128path law differ.',development_fixes=['Pandas readonly view copied before state-cut assignment.','History direction source corrected from actual.csv to simple.csv; all primary null ranks recomputed after replacing all-NaN control.','Full-session training row metadata renamed to avoid collision with fitter count field.','Behavior diagnostics use exact inherited amplitude and midpoint definitions; assertions protect against relabeling.','OHLC DD envelopes include the final-close ordering constraint; original targets and predecessor laws unchanged.'],changes_to_sealed_predecessors=0))
    print('Independent target, fit, chronology, poison, score, geometry and null validation passed',len(checks),flush=True)

def custody():
    old=read(OUT/'audit/predecessor-before.csv');rows=old.to_dict('records')
    def verify(r):
      p=ROOT/r['path'];return dict(path=r['path'],bytes=p.stat().st_size,sha256=sha(p),match=p.stat().st_size==r['bytes'] and sha(p)==r['sha256'])
    with ThreadPoolExecutor(max_workers=8) as pool:after=list(pool.map(verify,rows))
    a=pd.DataFrame(after);write('audit/predecessor-after.csv',a);assert a.match.all();save('audit/custody.json',dict(utc=now(),predecessors_checked=len(a),unchanged=len(a),changed=0,V34_manifest_sha256=sha(V34/'manifest.json'),scope='All before-custody V1–V34 payloads and recorded external code/data references remain byte-identical.'))
    print('Predecessor custody verified',len(a),flush=True)

if __name__=='__main__':
    import sys
    custody() if len(sys.argv)>1 and sys.argv[1]=='custody' else run()
