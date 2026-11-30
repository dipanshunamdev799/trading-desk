"""Common-endpoint price laws: sign, location, revision and bounded pooling tests."""
from .common import *
from .data import parents,native,features,lawbook,piece
from .fit import *
from research.nifty_forecast_v23.laws import Law,mix
from research.nifty_forecast_v24.laws import sign_projection,score

COLS=['gap_z','trend_z','reversal_z','log_rv_ratio']
FAMILIES=['V17/clock_structural','V21/anchor_asymmetry','V21/anchor_aggregate_position','V22/direct_factor_only']

def design(e,clock):
    f=features(clock).reindex(e.day);valid=f.available.fillna(False).to_numpy(bool)
    x=f[COLS].to_numpy();move=(f.known_move/f.trailing_sigma).to_numpy()[:,None]
    sets=mature_sets(e,f.decision_ns.fillna(0).to_numpy(np.int64));sets=[tr[valid[tr]] for tr in sets]
    return f,valid,x,move,sets

def main():
    if (OUT/'endpoints/cases.csv.gz').exists():raise RuntimeError('Preserve completed endpoint experiment')
    rows=[];alllaws=[];states=[];revision=[];nullcache={};familyrows=[]
    # Common underlying event/reference throughout A. Clock-relative scores are separate fields.
    def emit(e,i,clock,model,law,f,ntrain=0):
        c=e.iloc[i];prev=float(f.previous_close.iloc[i]);mark=float(f.mark.iloc[i]);y=float(c.actual)
        if not np.isfinite(mark) or mark<=0:return
        a=score(law,y,int(c.horizon));rebased=Law(law.atoms*(prev/mark)+(prev/mark-1),law.weights.copy());yc=(1+y)*prev/mark-1
        b=score(rebased,yc,int(c.horizon));idx=len(alllaws);alllaws.append(law)
        rows.append(dict(day=c.day,horizon=int(c.horizon),cohort=c.cohort,target=c.target,clock=clock,model=model,law=idx,n_train=ntrain,active=int(ntrain>=40),
            issue_ns=int(f.decision_ns.iloc[i]),mature_ns=int(c.mature_ns),reference=prev,mark=mark,actual_clock=yc,
            p_down=1-a['p'],median_ae=abs(a['median']-y),**a,**{'clock_'+k:b[k] for k in ['p','mean','median','brier','crps','log_loss','width80','cover80']},
            crps_price_units=a['crps']*prev,normalized_price_crps=a['crps']))
    for h in [5,21]:
        e,laws=parents(h);truth=e.actual.gt(0).to_numpy(float);p=e.p.to_numpy();ne,nl=native(h);nativebank=dict(zip(ne.day,nl));previous_p=p.copy();previous_law=laws;previous_clock='preauction_0855'
        for clock in ['preauction_0855',*LATE]:
            f,valid,x,move,tr=design(e,clock);nullcache[(h,clock)]=(e,f,valid,x,move,tr)
            probs={'no_update':p.copy(),'neutral':np.full(len(e),.5),'historical':p.copy()}
            probs['bias'],st=logit_series(p,truth,np.empty((len(e),0)),tr,True)
            states += [dict(horizon=h,clock=clock,model='bias',**q) for q in st]
            for i,t in enumerate(tr):
                if len(t)>=40:probs['historical'][i]=(truth[t].sum()+10)/(len(t)+20)
            if clock in LATE:
                for name,X in [('clock_update',x),('price_only',move),('delay5',np.roll(x,5,axis=0))]:
                    if name=='delay5':X[:5]=np.nan
                    probs[name],st=logit_series(p,truth,X,tr,True)
                    states += [dict(horizon=h,clock=clock,model=name,**q) for q in st]
                # Independent new information since prior clock, same target/event.
                pf=features(previous_clock).reindex(e.day);delta=move-(pf.known_move/pf.trailing_sigma).to_numpy()[:,None]
                probs['incremental_revision'],st=logit_series(previous_p,truth,delta,tr,True)
                states += [dict(horizon=h,clock=clock,model='incremental_revision',prior_clock=previous_clock,**q) for q in st]
            mu=np.array([l.weights@np.log1p(l.atoms) for l in laws]);residual=np.log1p(e.actual.to_numpy())-mu
            loc,st=linear_series(residual,move if clock in LATE else np.empty((len(e),0)),tr,states=True)
            loc=np.clip(.5*loc,-.02 if h==5 else -.05,.02 if h==5 else .05)
            states += [dict(horizon=h,clock=clock,model='location',**q) for q in st]
            updated=[]
            for i in range(len(e)):
                if not valid[i]:updated.append(laws[i]);continue
                for name,pp in probs.items():
                    law=laws[i] if name=='no_update' else sign_projection(laws[i],float(pp[i]))[0]
                    emit(e,i,clock,name,law,f,len(tr[i]) if name not in ['no_update','neutral'] else 0)
                loclaw=Law.build(np.expm1(np.log1p(laws[i].atoms)+loc[i]),laws[i].weights);emit(e,i,clock,'location',loclaw,f,len(tr[i]))
                if clock in LATE:
                    emit(e,i,clock,'native_reference',nativebank[e.day.iloc[i]],f)
                    cur=sign_projection(laws[i],float(probs['clock_update'][i]))[0];old=previous_law[i];dp=cur.positive()-old.positive();oldmu,oldvar=old.moments();newmu,newvar=cur.moments();yy=truth[i]
                    train=tr[i];prior_dp=np.asarray([r['delta_p'] for r in revision if r['horizon']==h and r['clock']==clock and r['day']<e.day.iloc[i]])
                    # Magnitude thresholds use fully matured matching prior forecast revisions only (below computed from arrays).
                    oldpro=previous_p;dps=probs['clock_update']-oldpro;threshold=np.quantile(abs(dps[train]),[1/3,2/3]) if len(train)>=40 else [np.nan,np.nan]
                    revision.append(dict(day=e.day.iloc[i],horizon=h,cohort=e.cohort.iloc[i],clock=clock,previous_clock=previous_clock,target=e.target.iloc[i],delta_p=dp,delta_mean=newmu-oldmu,delta_median=float(cur.quantiles(.5)-old.quantiles(.5)),delta_variance=newvar-oldvar,delta_width=float(np.diff(cur.quantiles([.1,.9]))[0]-np.diff(old.quantiles([.1,.9]))[0]),
                      prior_p=old.positive(),p=cur.positive(),actual=yy,reward=2*dp*(yy-old.positive()),revision_penalty=dp*dp,brier_gain=(yy-old.positive())**2-(yy-cur.positive())**2,crps_gain=old.crps(e.actual.iloc[i])-cur.crps(e.actual.iloc[i]),
                      magnitude_bin=int(np.searchsorted(threshold,abs(dp))) if len(train)>=40 else -1,threshold_low=threshold[0],threshold_high=threshold[1],n_train=len(train)))
                    updated.append(cur)
                else:updated.append(laws[i])
            if clock in LATE:previous_p=probs['clock_update'];previous_law=updated;previous_clock=clock
            print('Common-endpoint clocks',h,clock,'valid',int(valid.sum()),flush=True)
        # Previous17 exact replay: no next-morning predictor/law is borrowed.
        pe,pl=parents(h,'previous_1700');pf=features('previous_1700').reindex(pe.day)
        for i,l in enumerate(pl):emit(pe,i,'previous_1700','archived_previous_parent',l,pf)
        # Small, explicitly duplicated family-pooling control suite at the actual08:55 clock.
        experts=read_csv(V23/'matched-expert-cases.csv.gz',float_precision='round_trip');book=lawbook(V23/'matched-expert-laws.npz')
        ex=experts[experts.horizon.eq(h)&experts.clock.eq('preauction_0855')&experts.expert.isin(FAMILIES)].set_index(['day','expert'])
        P=np.array([[ex.loc[(day,fam),'p'] for fam in FAMILIES] for day in e.day]);Y=truth;f,valid,_,_,tr=design(e,'preauction_0855')
        from scipy.optimize import minimize
        pool=np.full(len(e),np.nan);st=[]
        for j,t in enumerate(tr):
            if len(t)<40:continue
            prior=np.full(4,.25)
            obj=lambda w: np.sum((P[t]@w-Y[t])**2)+20*np.sum((w-prior)**2)
            jac=lambda w: 2*P[t].T@(P[t]@w-Y[t])+40*(w-prior)
            fit=minimize(obj,prior,jac=jac,bounds=[(0,1)]*4,constraints=[dict(type='eq',fun=lambda w:w.sum()-1,jac=lambda w:np.ones(4))],method='SLSQP',options=dict(ftol=1e-11,maxiter=100))
            assert fit.success
            pool[j]=P[j]@fit.x;st.append(dict(i=j,train=t,weights=fit.x))
        states += [dict(horizon=h,clock='preauction_0855',model='chronological_pool',**q) for q in st]
        for i,day in enumerate(e.day):
            members=[piece(book,ex.loc[(day,fam),'law']) for fam in FAMILIES]
            equal=mix(members);grid=(np.arange(257)+.5)/257;median=Law.build(np.median(np.array([a.quantiles(grid) for a in members]),axis=0))
            learned=sign_projection(laws[i],pool[i])[0] if len(tr[i])>=40 else laws[i]
            for name,law in [('equal_family_pool',equal),('median_family_pool',median),('chronological_pool',learned)]:emit(e,i,'preauction_0855',name,law,f,len(tr[i]) if name=='chronological_pool' else 0)
            familyrows.append(dict(day=day,horizon=h,cohort=e.cohort.iloc[i],disagreement=float(np.std(P[i])),mean_probability=float(np.mean(P[i])),**{f'p_{j}':float(P[i,j]) for j in range(4)}))
    write('endpoints/cases.csv.gz',pd.DataFrame(rows));write('revisions/cases.csv.gz',pd.DataFrame(revision));write('disagreement/family-probabilities.csv',pd.DataFrame(familyrows));save('endpoints/fitted-states.json',states)
    sizes=[len(l.atoms) for l in alllaws];np.savez_compressed(target('endpoints/laws.npz'),atoms=np.concatenate([l.atoms for l in alllaws]),weights=np.concatenate([l.weights for l in alllaws]),offsets=np.r_[0,np.cumsum(sizes)])
    save('endpoints/law-definition.json',dict(common='Arithmetic return from original prior official close; eventP_target>P_previous_close; exactsame endpoint acrossclocks',clock='Rebase everyatom by (1+atom)*previousclose/clockmark-1, unchangedweights; actualrebasedidentically. No-updateprice-lawremainsidentical.',score_note='Comparingclock-relativep acrossclocks changes the event. Mainclockcomparison usescommon-eventBrierandcommon-numeraireCRPS.',fallback='Exactparent for<40 maturedparentforecasts',pool_note='Pooling is prior-work audit, not new independent families; quantilemedian is a valid marginal law, not a fulljointscenario model'))
    print('Saved complete endpoint laws',len(rows),flush=True)

if __name__=='__main__':main()
