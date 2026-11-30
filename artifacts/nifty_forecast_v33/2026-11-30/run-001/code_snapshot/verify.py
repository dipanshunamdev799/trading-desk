"""Independent scores, latency/maturity, future poisoning and representation invariance."""
from .evaluate import *

def crps_independent(a,y):
    # Integral of empirical CDF^2 against a point mass; independent of rank-dot scoring formula.
    a=np.sort(a);z=np.unique(np.r_[a,y]);mid=(z[:-1]+z[1:])/2;F=np.searchsorted(a,mid,side='right')/len(a);return np.sum(np.diff(z)*(F-(mid>=y))**2)

def main():
    pan=read(OUT/'database/panel.csv.gz');av=read(OUT/'database/availability.csv.gz');eligible=av[av.eligible];assert (eligible.available_ns<=eligible.decision_ns).all();assert pan.day.between(FIRST,FREEZE).all()
    tests=[]
    for mode in ['core','clocks','groups']:
      f=read(OUT/f'models/{mode}-scores.csv.gz');z=np.load(OUT/f'laws/{mode}-laws.npz');a=z['atoms'];off=z['offsets'];errs=[];errs2=[]
      assert not f.duplicated(['day','clock','target','model']).any();assert (f.latest_label_ns<f.decision_ns).all();assert (f.train_last<f.day).all()
      for r in f.itertuples():
        atoms=a[off[r.law]:off[r.law+1]];p=np.count_nonzero(atoms>0)/len(atoms);errs.append(max(abs(p-r.p_up),abs((p-(r.actual>0))**2-r.brier),abs(atoms.mean()-r.mean)))
      for r in f.iloc[np.linspace(0,len(f)-1,80,dtype=int)].itertuples():
        atom=a[off[r.law]:off[r.law+1]];errs2.append(abs(crps_independent(atom,r.actual)-r.crps))
      tests.append(dict(check=mode+'_scores',n=len(f),max_event_mean_error=max(errs),max_independent_CRPS_error=max(errs2),matured_labels=True));assert max(errs)<1e-12 and max(errs2)<1e-12
    x,y=data('0855');rows=[];reg=json.loads((OUT/'candidate-registration.json').read_text())
    for key in TARGETS:
      cols=columns(x,reg['nominated'][key])
      for i in [80,180,260,360,450]:
        a=one(x,y,i,key,cols)
        if a is None:continue
        poisoned=x.copy();yp=y.copy();poisoned.loc[i+1:,[c for c in poisoned.select_dtypes(include='number') if c not in ['i','decision_ns']]]=1e8;yp.loc[i+1:,key]=-1e8
        b=one(poisoned,yp,i,key,cols);error=float(np.max(np.abs(a[0]-b[0])));assert error==0
        duplicate=x.copy();extra=[]
        for k,c in enumerate(cols):
          duplicate['copy_'+str(k)]=duplicate[c];extra.append('copy_'+str(k))
        b=one(duplicate,y,i,key,cols+extra);de=float(np.max(np.abs(a[0]-b[0])));assert de<1e-12
        rows.append(dict(target=key,i=i,day=x.day.iloc[i],future_row_poison_error=error,duplicate_feature_error=de))
    write('audit/poison-duplicate-checks.csv',pd.DataFrame(rows))
    # A source-level poison changes all unavailable foreign observations before the asof extraction.
    source=read(prior(22)/'international-daily-book.csv.gz');source=source[source.day.between(FIRST,FREEZE)].copy();source['known']=pd.to_datetime(source.available,utc=True).dt.as_unit('ns').astype('int64');poisons=[]
    for day,c in [('2025-05-05','0855'),('2026-03-09','0855'),('2026-11-02','previous_1815')]:
      r=pan[pan.day.eq(day)&pan.clock.eq(c)]
      if not len(r):continue
      issue=int(r.decision_ns.iloc[0])
      for code in ['us','japan','germany']:
        q=source[source.code.eq(code)].sort_values('known');t=q[q.known.le(issue)];j=t.index[-1];base=float(q.loc[j,'close']);mut=q.copy();mut.loc[mut.known>issue,'close']=1e9;again=float(mut[mut.known.le(issue)].close.iloc[-1]);assert base==again;poisons.append(dict(day=day,clock=c,code=code,selected_available_ns=int(q.loc[j,'known']),decision_ns=issue,source_future_poison_error=abs(base-again)))
    write('audit/raw-source-poison.csv',pd.DataFrame(poisons));write('audit/independent-score-checks.csv',pd.DataFrame(tests));save('audit/validation.json',dict(utc=now(),availability_rows=len(av),eligible_source_rows=len(eligible),future_source_violations=0,score_rebuilds=tests,feature_poison_tests=len(rows),source_poison_tests=len(poisons),duplicate_invariant=True,source_vintage_limitation='Availability buffers are audited assumptions where original old delivery receipts do not exist; this check cannot manufacture receipts.'))
    # Source inspection and population coverage. Optional200-session indicators never shrink price-only population.
    pop=[]
    for c in CLOCKS:
      f=pan[pan.clock.eq(c)];row=dict(clock=c,source_sessions=len(f),reference_eligible=int(f.eligible.sum()),gift_observed=int(f.gift_latest.notna().sum()),iv_observed=int(f.iv_prev.notna().sum()),breadth_observed=int(f.allEQ_advance.notna().sum()),ema200_observed=int(f.ema200_slope.notna().sum()),technical_head_complete=int(f.reindex(columns=GROUPS['technical']).notna().all(axis=1).sum()))
      for mode in ['core','clocks']:
        s=read(OUT/f'models/{mode}-scores.csv.gz');s=s[s.clock.eq(c)&s.model.eq('control')]
        for k,g in s.groupby('target'):row[k+'_evaluated']=len(g);row[k+'_confirmatory']=int(g.day.gt(DEV_END).sum())
      pop.append(row)
    write('database/populations.csv',pd.DataFrame(pop));print('Independent law/source/chronology/duplicate checks passed',flush=True)

def scenario_check():
    z=np.load(OUT/'scenarios/laws.npz');a=z['atoms'];columns=z['columns'].tolist();get=lambda c:a[:,:,columns.index(c)];o=get('open_log');h=get('high_log');l=get('low_log');c=get('close_log');err=np.max(np.abs((1+get('daily'))-(1+get('gap'))*(1+get('regular'))));assert (h>=np.maximum(o,c)).all() and (l<=np.minimum(o,c)).all();assert (get('rv5')>=0).all();assert (get('drawdown')<=h-l+1e-12).all();assert err<1e-12
    e=read(OUT/'scenarios/barriers.csv.gz');e=e[e.already_touched];assert (e.probability==1).all()
    s=read(OUT/'scenarios/scores.csv.gz');idx=read(OUT/'scenarios/index.csv');errs=[]
    for r in s[s.crps.notna()].iloc[::max(1,len(s)//150)].itertuples():errs.append(abs(crps_independent(get(r.target)[r.law],r.actual)-r.crps))
    save('audit/scenario-validation.json',dict(laws=len(a),atoms=int(a.shape[0]*a.shape[1]),valid_candles=True,nonnegative_variance=True,compounding_error=float(err),closegrid_drawdown_within_range=True,already_touched_barriers_certain=len(e),independent_CRPS_error=max(errs)));print('Joint law independent validation passed',flush=True)

def null_audit():
    actual=read(OUT/'nulls/worlds-000-001.csv');core=read(OUT/'models/core-scores.csv.gz');core=core[core.day.gt(DEV_END)];rows=[]
    for r in actual.itertuples():
      c=core[(core.clock==r.clock)&(core.target==r.target)&(core.model==r.model)].primary_loss.mean();b=core[(core.clock==r.clock)&(core.target==r.target)&core.model.eq('control')].primary_loss.mean();rows.append(dict(clock=r.clock,target=r.target,model=r.model,n=r.n,candidate_error=abs(c-r.loss),parent_error=abs(b-r.control_loss),gain_error=abs((b-c)-r.gain)))
    f=pd.DataFrame(rows);write('audit/null-world0-exact-replay.csv',f);assert f[['candidate_error','parent_error','gain_error']].max().max()<1e-10
    dev=read(OUT/'nulls/development-000-001.csv');real=read(OUT/'development/group-summary.csv');m=dev.merge(real,on=['target','group'],suffixes=('','_real'));assert (m.loss-m.loss_real).abs().max()<1e-10
    save('audit/null-replay.json',dict(max_candidate_error=f.candidate_error.max(),max_gain_error=f.gain_error.max(),max_development_error=(m.loss-m.loss_real).abs().max(),actual_selection_reproduced=True));print('Null world0 fullselection matches actual',flush=True)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1 and sys.argv[1]=='scenario':scenario_check()
    elif len(sys.argv)>1 and sys.argv[1]=='null':null_audit()
    else:main()
