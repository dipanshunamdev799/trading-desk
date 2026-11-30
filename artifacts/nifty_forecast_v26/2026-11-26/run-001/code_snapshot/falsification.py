"""H10: coherent daily-OHLC block worlds, actual geometry refits and causal selection."""
import copy,gzip,time,joblib
from .common import *
from .database import make_dataset,endogenous,eligible
from .models import predict

FAMILY=['volatility_joint','joint_joint','geometry_tilt','independent_scale_shape']
REFERENCE='unconditional_joint'
ARMS=[REFERENCE]+FAMILY
FIELDS=['terminal','range','normalized_range','efficiency','rv','drawdown','variance_hhi']
LOSSES=['brier','crps','range_crps','normalized_range_crps','efficiency_crps','rv_crps','drawdown_crps','expansion_brier']
REPLICATES=39
DRAWS=512
FOUT=OUT/'falsification'

def path_metrics(path):
    p=path.astype(float);c=p[:,:,3];r=np.diff(np.c_[np.zeros(len(p)),c],axis=1);ss=np.square(r).sum(axis=1);cp=np.c_[np.zeros(len(p)),c]
    return dict(terminal=np.expm1(c[:,-1]),range=np.exp(p[:,:,1].max(axis=1))-np.exp(p[:,:,2].min(axis=1)),normalized_range=(p[:,:,1].max(axis=1)-p[:,:,2].min(axis=1))/np.maximum(np.sqrt(ss),1e-12),efficiency=np.divide(abs(c[:,-1]),abs(r).sum(axis=1),out=np.zeros(len(p)),where=abs(r).sum(axis=1)>0),rv=np.sqrt(252*ss/p.shape[1]),drawdown=(1-np.exp(cp-np.maximum.accumulate(cp,axis=1))).max(axis=1),variance_hhi=np.square(np.square(r)/np.maximum(ss[:,None],1e-24)).sum(axis=1))

def crps(a,y):
    a=np.sort(np.asarray(a,float));n=len(a)
    return float(np.mean(abs(a-y))-a@((2*np.arange(n)+1-n)/(n*n)))

def score_fields(values,actual,anchor):
    p=float((values['terminal']>0).mean());yes=actual['terminal']>0;exp=float((values['rv']>1.25*anchor).mean());ey=actual['rv']>1.25*anchor
    row=dict(p=p,brier=(p-yes)**2,log_loss=float(-np.log(np.clip(p if yes else 1-p,EPS,1-EPS))),expansion_p=exp,expansion_brier=(exp-ey)**2)
    for field in FIELDS:
        a=values[field];row[('crps' if field=='terminal' else field+'_crps')]=crps(a,actual[field]);row[field+'_mean']=float(a.mean())
    return row

def base_local(frame):
    return np.log(frame[['open','high','low','close']].to_numpy(float)/frame.previous_close.to_numpy()[:,None])

def build_world(frame,local,order):
    f=frame.copy();q=local[order];close=np.r_[float(frame.close.iloc[0]),float(frame.close.iloc[0])*np.exp(np.cumsum(q[1:,3]))];previous=np.r_[np.nan,close[:-1]]
    prices=previous[:,None]*np.exp(q);prices[0]=frame[['open','high','low','close']].iloc[0]
    for j,k in enumerate(['open','high','low','close']):f[k]=prices[:,j]
    f['previous_close']=previous;f['daily_log']=q[:,3];f['overnight_log']=q[:,0];f['regular_log']=q[:,3]-q[:,0]
    f['prior_daily_return']=f.daily_log.shift();f['trailing_sigma']=f.daily_log.shift().rolling(21,min_periods=15).std();f['log_trailing_sigma']=np.log(f.trailing_sigma.clip(lower=.002))
    return endogenous(f)

def orders(frame):
    n=len(frame);out=[np.arange(n)]
    blocks=[np.arange(k,min(k+21,n)) for k in range(21,n,21)]
    for rep in range(1,REPLICATES+1):
        rng=np.random.default_rng(SEED+29000+rep);out.append(np.r_[np.arange(21),np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])])
    return np.stack(out)

def original_panel():
    q=pd.read_csv(V25/'reproduction/benchmark-cases.csv.gz')
    return q[q.horizon.eq(21)&q.model.eq('V23_sign')].sort_values('day').reset_index(drop=True)

def invariant_checks(frame,d,table):
    checks=[]
    for day in table.day.iloc[[0,len(table)//2,len(table)-1]]:
        i=frame.index.get_loc(day);base,meta=predict(d,i,DRAWS,arms=ARMS)
        poisoned=copy.deepcopy(d);start=i-d['h']+1
        poisoned['paths'][start:]=999
        for values in poisoned['geometry'].values():values[start:]=999
        poisoned['x'][i+1:]=999;poisoned['anchor'][i+1:]=999
        duplicate=copy.deepcopy(d);duplicate['x']=np.c_[d['x'],d['x'][:,0]]
        for label,changed in [('unmatured_geometry_future_state_poison',poisoned),('exact_duplicate_feature',duplicate)]:
            panel,_=predict(changed,i,DRAWS,arms=ARMS)
            for name in ARMS:
                assert np.array_equal(panel[name],base[name]),(day,name,label)
                checks.append(dict(day=day,model=name,test=label,path_sha256=hashlib.sha256(base[name].tobytes()).hexdigest(),passed=True))
        assert max(meta['training'])+21<=i
    return checks

def run_world(rep,frame,d,table):
    count=len(table);support={k:np.empty((len(ARMS),count,DRAWS),float) for k in FIELDS};rows=[];fitstates=[];recipes=[]
    for j,row in enumerate(table.itertuples()):
        i=frame.index.get_loc(row.day);panel,meta=predict(d,i,DRAWS,arms=ARMS)
        actual={k:float(d['geometry'][k][i]) for k in FIELDS};anchor=float(d['anchor'][i])
        for m,name in enumerate(ARMS):
            p=panel[name];values=path_metrics(p)
            for field in FIELDS:support[field][m,j]=values[field]
            rows.append(dict(replicate=rep,day=row.day,horizon=21,target=row.target,cohort=row.cohort,issue_ns=int(row.issue_ns),mature_ns=int(row.mature_ns),model=name,law=m*count+j,actual=actual['terminal'],actual_range=actual['range'],actual_normalized_range=actual['normalized_range'],actual_efficiency=actual['efficiency'],actual_rv=actual['rv'],anchor=anchor,**score_fields(values,actual,anchor)))
            recipes.append(dict(day=row.day,**meta['recipes'][name]))
        fitstates.append(dict(day=row.day,fit=meta['fit'],training=meta['training']))
    f=pd.DataFrame(rows);selected=[];last=[]
    pivot=f[f.model.isin(FAMILY)].pivot(index='day',columns='model',values='range_crps').reindex(table.day)
    for i,row in enumerate(table.itertuples()):
        cut=int(pd.Timestamp(row.day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value);tr=np.flatnonzero((table.mature_ns.to_numpy()<cut)&(np.arange(count)<i))[-126:]
        chosen=str(pivot.iloc[tr].mean().idxmin()) if len(tr)>=34 else 'volatility_joint'
        case=f[f.day.eq(row.day)&f.model.eq(chosen)].iloc[0].to_dict();case['selected_model']=chosen;case['model']='causal_range_selector';case['selection_train_n']=len(tr);case['last_selection_mature_ns']=int(table.mature_ns.iloc[tr].max()) if len(tr) else None;selected.append(case);last.append(chosen)
    f=pd.concat([f,pd.DataFrame(selected)],ignore_index=True)
    write(f'falsification/worlds/cases-{rep:02}.csv.gz',f)
    np.savez_compressed(FOUT/f'worlds/laws-{rep:02}.npz',models=np.array(ARMS),days=table.day.to_numpy(dtype='U10'),**support)
    with gzip.open(FOUT/f'worlds/fitted-{rep:02}.json.gz','wt',encoding='utf-8') as handle:json.dump(clean(fitstates),handle,allow_nan=False)
    save(f'falsification/worlds/recipes-{rep:02}.json',recipes)
    stats=dict(replicate=rep,selection_counts=pd.Series(last).value_counts().to_dict(),selection_changes=int(np.sum(np.array(last[1:])!=np.array(last[:-1]))))
    means=f.groupby('model')[LOSSES].mean()
    for metric in LOSSES:
        stats['selected_'+metric+'_gain']=float(means.at[REFERENCE,metric]-means.at['causal_range_selector',metric])
        stats['best_'+metric+'_gain']=float(means.at[REFERENCE,metric]-means.loc[FAMILY,metric].min())
    save(f'falsification/worlds/summary-{rep:02}.json',stats)
    return stats

def replay_checks(frame,original,table,permutations,local):
    tests=[]
    for rep in [0,1,17,39]:
        world=frame if rep==0 else build_world(frame,local,permutations[rep]);d=original if rep==0 else make_dataset(world,21)
        recipes=read(f'falsification/worlds/recipes-{rep:02}.json');lookup={(r['day'],r['model']):r for r in recipes}
        with np.load(FOUT/f'worlds/laws-{rep:02}.npz') as z:
            for j in [0,len(table)//2,len(table)-1]:
                day=table.day.iloc[j];i=world.index.get_loc(day);panel,_=predict(d,i,DRAWS,arms=ARMS)
                for m,name in enumerate(ARMS):
                    p=panel[name];digest=hashlib.sha256(p.tobytes()).hexdigest();assert digest==lookup[day,name]['path_sha256']
                    values=path_metrics(p)
                    for field in FIELDS:np.testing.assert_array_equal(values[field],z[field][m,j])
                    tests.append(dict(replicate=rep,day=day,model=name,path_sha256=digest,passed=True))
    return tests

def summarize(reg,tests,replays):
    statistics=pd.DataFrame([read(f'falsification/worlds/summary-{rep:02}.json') for rep in range(REPLICATES+1)]);write('falsification/world-statistics.csv',statistics)
    ranks=[]
    for name in statistics:
        if not name.endswith('_gain'):continue
        actual=float(statistics.loc[0,name]);null=statistics.loc[1:,name].to_numpy(float);exceed=int((null>=actual).sum())
        ranks.append(dict(statistic=name,observed=actual,null_count_at_least_observed=exceed,replicates=REPLICATES,rank_fraction=(1+exceed)/(REPLICATES+1),null_mean=float(null.mean()),null_min=float(null.min()),null_max=float(null.max())))
    ranks=pd.DataFrame(ranks);write('falsification/ranks.csv',ranks)
    observed=pd.read_csv(FOUT/'worlds/cases-00.csv.gz');summary=observed.groupby('model',as_index=False)[LOSSES].mean();write('falsification/observed-summary.csv',summary)
    save('falsification/invariance-tests.json',tests);save('falsification/replay-tests.json',replays)
    for name,digest in reg['source_hashes'].items():assert sha(ROOT/name)==digest,name
    for name,digest in reg['input_hashes'].items():assert sha(ROOT/name)==digest,name
    save('falsification/receipt.json',dict(recorded_at_utc=now(),worlds=40,null_worlds=39,origins_per_world=217,models_per_world=5,unique_full_path_laws=40*217*5,case_scores_including_causal_selector=40*217*6,scenarios_per_law=DRAWS,finite_weights='Exactly1/512; all seven retained scalar supports are projections of the same fullOHLCsupport; selector reuses its chosen complete law.',complete_laws='Every full21-session OHLCsupport is losslessly reconstructible from frozenoriginalframe,permutation,models.predict,seed,n andsavedfulllawSHA256. Donor IDs,scale IDs,origin transforms andgeometryRidgecoefs retained.',source_hashes=reg['source_hashes'],input_hashes=reg['input_hashes'],future_copy_sentinels=len(tests),exact_full_support_replays=len(replays),scope=reg['scope']))
    cols=['model','brier','crps','range_crps','normalized_range_crps','efficiency_crps','expansion_brier']
    rankcols=['statistic','observed','null_count_at_least_observed','rank_fraction']
    def table(f):
        return '| '+' | '.join(f.columns)+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(f'{v:.9f}' if isinstance(v,(float,np.floating)) else str(v) for v in row)+' |' for row in f.itertuples(index=False,name=None))
    body=f'''H10 ran the actual conditional historical-path/geometry estimators in the observed world and39 fixed null worlds, on all217 original monthly origins, with512 common scenarios per law. The four candidates are volatility-conditioned joint donors,joint-state donors,Ridge-geometry tilted donors,and independent scale/shape donors. The comparator is unconditional joint donors. A causal selector chooses the lowest past rangeCRPS from at most126 fully matured earlier original forecasts,requires34,and otherwise uses the predefined volatility-conditioned fallback. Original targets,09:10 issue clocks and08:55 feature cutoffs are preserved; a selected law remains a complete already generated path law.

{table(summary[cols])}

{table(ranks[rankcols])}

The null reorders complete daily localized OHLC increments in contiguous21-session blocks after the first21 sessions, then rebuilds a globally consistent price tape and every overlapping horizon label. Intraday high/low geometry stays attached to its own daily return; no unavailable intrabar ordering is inferred. Each world recomputes its own prior momentum5/21,directional efficiency21,variance concentration21,trailingRMS andIV/RMS ratio. All origin-only kernel transformations and Ridge geometry targets/coefficients are refitted. The observed world uses the untouched original dataset,avoiding false differences from counterfactual reconstruction rounding. The original exogenous positioning,corporate,breadth,IV anddatedcontribution tapes remain conditioning variables,so this tests timing/alignment and bounded geometry selection conditional on those tapes,not a fully simulated economic market or every parameter family. Blocks preserve local within-block daily dependence; block boundaries deliberately disrupt longer alignment. Thirty-nine nulls provide rank resolution0.025,and separate metric ranks are not a joint correction across all objectives or cumulativeV1–V26 research.

The archive retains43,400 distinct complete joint laws and52,080 score rows including the selector. Seven exact finite512-atom scalar projections are stored per law; uniform weights and full-OHLC hash recipes retain the joint coupling. The selector does not create a new independent forecast episode. {len(tests)} unmatured-label/future-state poisoning and exact-copy path tests passed,and{len(replays)} complete supports were reconstructed with byte-identical OHLC hashes and scalar arrays. Original state-volatility corrections fromV25 remain intact; these donor geometry laws do not revert to the withdrawn GJR-sigma feature substitution.

The geometry-informed endpoint stackers,scheduled interactions,VAR mechanism ablations andparameter uncertainty models are outside this four-family null. Their paired exposed-history scores do not acquire H10 coverage by association. Main research comparisons separately preserve all265 weekly/217monthly origins,the173/92 and141/76 cohorts,all5/21 disjoint phases,proper scores,calibration and21/42-block family intervals. Independent arithmetic/formula checks are in the reviewer receipt. More simulation draws or null worlds do not supply new independent market history.

[Registration](falsification/registration.json) · [Observed scores](falsification/observed-summary.csv) · [Null ranks](falsification/ranks.csv) · [All world summaries](falsification/world-statistics.csv) · [Future/copy sentinels](falsification/invariance-tests.json) · [Full-support replays](falsification/replay-tests.json) · [Custody](falsification/receipt.json).'''
    report(14,body)
    return ranks

def main():
    prep=joblib.load(OUT/'database/preparation.joblib');frame=prep['frame'];original=prep['datasets'][21];table=original_panel();local=base_local(frame);permutations=orders(frame)
    FOUT.mkdir(exist_ok=True);(FOUT/'worlds').mkdir(exist_ok=True)
    source_names=['common.py','geometry.py','database.py','models.py','falsification.py']
    inputs=[OUT/'database/preparation.joblib',V25/'reproduction/benchmark-cases.csv.gz']
    reg=dict(registered_at_utc=now(),parent_hypothesis='H10',family=FAMILY,reference=REFERENCE,replicates=REPLICATES,draws=DRAWS,selector='RangeCRPS;past126fullymatured,min34;volatility_jointfallback;no retrospectivecriterionselection.',block=21,fixed_initial_sessions=21,scope='Conditional daily-OHLC block alignment null with consistent overlapping targets; exogenousIV/position/corporate/breadth/contribution tapes held; refit actualorigin transforms andgeometryRidge. Doesnotcover endpointstackers,VARablationorallV26search.',source_hashes={(SRC/name).relative_to(ROOT).as_posix():sha(SRC/name) for name in source_names},input_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in inputs})
    if (FOUT/'registration.json').exists():
        old=read('falsification/registration.json');assert old['source_hashes']==reg['source_hashes'] and old['input_hashes']==reg['input_hashes'];reg=old
    else:save('falsification/registration.json',reg)
    np.savez_compressed(FOUT/'daily-world-construction.npz',days=frame.index.to_numpy(dtype='U10'),original_daily_local_ohlc=local,permutations=permutations)
    tests=invariant_checks(frame,original,table);start=time.monotonic()
    for rep in range(REPLICATES+1):
        if (FOUT/f'worlds/summary-{rep:02}.json').exists():continue
        world=frame if rep==0 else build_world(frame,local,permutations[rep]);d=original if rep==0 else make_dataset(world,21)
        write(f'falsification/worlds/frame-{rep:02}.csv.gz',world.reset_index())
        row=run_world(rep,world,d,table);print(f'H10world{rep:02}/39 rangegain={row["selected_range_crps_gain"]:.9f},normalizedgain={row["selected_normalized_range_crps_gain"]:.9f},elapsed{time.monotonic()-start:.1f}s',flush=True)
    replays=replay_checks(frame,original,table,permutations,local);ranks=summarize(reg,tests,replays)
    print('H10complete:',len(ranks),'boundedstatisticranks.',flush=True)

if __name__=='__main__':main()
