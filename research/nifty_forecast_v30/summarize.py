from .common import *
from functools import lru_cache
PRIMARY_METRICS=['rv_crps','rv_mae','qlike','expand25_brier','contract20_brier','downvar_crps','upvar_crps','range_crps','drawdown_crps','endpoint_crps']

@lru_cache(maxsize=32)
def draws(n,b):
    rng=np.random.default_rng(SEED+n*17+b);s=rng.integers(0,n,(999,int(np.ceil(n/b))));return ((s[:,:,None]+np.arange(b))%n).reshape(999,-1)[:,:n].astype(np.int16)
def ci(x,b):
    x=np.asarray(x,float);return np.quantile(np.mean(x[draws(len(x),b)],axis=1),[.025,.975]) if len(x)>2 else [np.nan,np.nan]
def aggregates(d,keys):
    numeric=[c for c in d.select_dtypes(include='number').columns if c not in keys+['rv_law','n_train']];g=d.groupby(keys);out=g[numeric].mean();out['n']=g.size();return out.reset_index()
def contrasts(d,base='parent'):
    out=[];phases=[];m=read_csv(OUT/'database/daily.csv',index_col=0);pos=dict(zip(m.index,range(len(m))))
    for key,g in d.groupby(['problem','horizon','parent','clock']):
        b=g[g.model.eq(base)].set_index('day')
        if not len(b):continue
        for model,v in g.groupby('model'):
            if model==base:continue
            z=v.set_index('day').join(b[PRIMARY_METRICS],rsuffix='_base',how='inner').sort_index()
            for metric in PRIMARY_METRICS:
                diff=z[metric+'_base']-z[metric];q=dict(zip(['problem','horizon','parent','clock'],key));q.update(model=model,metric=metric,n=len(z),parent_mean=z[metric+'_base'].mean(),candidate_mean=z[metric].mean(),gain=diff.mean(),early_gain=diff[z.cohort.eq('early')].mean(),later_gain=diff[z.cohort.eq('later')].mean())
                for bl in [21,42]:q[f'low{bl}'],q[f'high{bl}']=ci(diff,bl)
                pg=[]
                for p in range(int(key[1])):
                    dd=diff[[pos[d]%int(key[1])==p for d in z.index]]
                    if len(dd):pg.append(dd.mean());phases.append(dict(**dict(zip(['problem','horizon','parent','clock'],key)),model=model,metric=metric,phase=p,n=len(dd),gain=dd.mean()))
                q['positive_phase_fraction']=np.mean(np.array(pg)>0);out.append(q)
    return pd.DataFrame(out),pd.DataFrame(phases)

def main():
    d=read_csv(OUT/'scores/future-C.csv.gz');params=read_csv(OUT/'models/parameters.csv').set_index(['day','parent','clock']);repair=[]
    for model,g in d.groupby('model'):
        for i,q in g.iterrows():
            p=params.loc[q.day,q.parent,q.clock];n=int(p.n_tilt if model=='term_tilt' else (p.n_asym if model=='asymmetry' else p.n_train));n=0 if model in ['parent','fixed_shape'] else n
            if int(q.n_train)!=n:repair.append(dict(row=i,model=model,old=int(q.n_train),correct=n))
            d.loc[i,'n_train']=n;d.loc[i,'active']=n>=40
    
    if repair or not (OUT/'verification/training-count-label-audit.csv').exists():write('verification/training-count-label-audit.csv',pd.DataFrame(repair,columns=['row','model','old','correct']))
    write('scores/future-C.csv.gz',d)
    write('comparison/C-complete.csv',aggregates(d,['horizon','parent','clock','model']));primary=d[d.horizon.isin([5,21])];iv,ph=contrasts(primary);write('comparison/C-paired-intervals.csv',iv);write('comparison/C-phases.csv',ph)
    for cohort in ['early','later']:write('comparison/C-'+cohort+'.csv',aggregates(d[d.cohort.eq(cohort)],['horizon','parent','clock','model']))
    a=read_csv(OUT/'scores/fixed-A-remaining-B.csv.gz');a.rename(columns={'problem':'problem'},inplace=True);write('comparison/A-B-complete.csv',aggregates(a,['problem','horizon','parent','clock','model']))
    # A attribution steps telescope in declaredorder; not a unique causalallocation.
    order=['unchanged','time_only','return_time','prefix_geometry_time','past_remaining','conditional_remaining','combined'];r=[]
    for key,g in a[a.problem.eq('A')].groupby(['horizon','parent','clock']):
        means=g.groupby('model')[['rv_crps','range_crps','drawdown_crps','endpoint_crps']].mean()
        for old,new in zip(order[:-1],order[1:]):
            for metric in means:r.append(dict(horizon=key[0],parent=key[1],clock=key[2],step_from=old,step_to=new,metric=metric,old_score=means.loc[old,metric],new_score=means.loc[new,metric],gain=means.loc[old,metric]-means.loc[new,metric]))
    write('comparison/A-attribution-steps.csv',pd.DataFrame(r))
    band=read_csv(OUT/'scores/term-bands.csv.gz');m=read_csv(OUT/'database/daily.csv',index_col=0);ref={(day,clock):252*np.mean(m.daily_log.iloc[max(1,m.index.get_loc(day)-(20 if clock=='1815' else 21)):m.index.get_loc(day)+(1 if clock=='1815' else 0)].to_numpy()**2) for day in band.day.unique() for clock in ['1500','1815']}
    for label,factor,op in [('expand',1.25**2,'gt'),('contract',.8**2,'lt'),('extreme',4.,'gt')]:
        boundary=np.array([ref[(r.day,r.clock)] for r in band.itertuples()])*factor;event=band.actual_variance<boundary if op=='lt' else band.actual_variance>boundary;band[label+'_event']=event.astype(int);band[label+'_brier']=(band[label+'_p']-event)**2
    write('scores/term-bands.csv.gz',band);write('comparison/term-bands.csv',aggregates(band,['parent','clock','model','first','last']))
    state=[]
    for key,g in band.groupby(['parent','clock','model']):
        table=g.pivot(index='day',columns='last',values='variance_mean');days=table.dropna().index
        for day in days:
            cur=table.loc[day];front=(cur[1]+cur[2]+cur[3]+2*cur[5])/5;back=(5*cur[10]+5*cur[15]+6*cur[21])/16;ratio=front/max(back,1e-10);level=(5*front+16*back)/21/max(ref[(day,key[1])],1e-10);i=m.index.get_loc(day)
            hist=table.loc[table.index<day].dropna();hist=hist[[m.index.get_loc(x)+21<i for x in hist.index]]
            name='insufficient_matured_history';cuts=[np.nan]*4
            if len(hist)>=40:
                fr=(hist[1]+hist[2]+hist[3]+2*hist[5])/5;bk=(5*hist[10]+5*hist[15]+6*hist[21])/16;rr=fr/bk;ll=(5*fr+16*bk)/21/np.array([ref[(x,key[1])] for x in hist.index]);lo,hi=np.quantile(rr,[1/3,2/3]);l0,l1=np.quantile(ll,[1/3,2/3]);cuts=[lo,hi,l0,l1]
                name='rapid_normalization' if ratio>hi and back/ref[(day,key[1])]<l0 else ('front_loaded' if ratio>hi else ('delayed' if ratio<lo else ('persistent_elevated' if level>l1 else 'uniform')))
            state.append(dict(day=day,parent=key[0],clock=key[1],model=key[2],state=name,front_back_ratio=ratio,relative_level=level,n_train=len(hist),ratio_low=cuts[0],ratio_high=cuts[1],level_low=cuts[2],level_high=cuts[3]))
    write('comparison/term-structure-states.csv',pd.DataFrame(state))
    ne=read_csv(OUT/'scores/direction-neutral.csv.gz');write('comparison/direction-neutral.csv',aggregates(ne,['horizon','parent','clock','model']))
    survivor=read_csv(OUT/'decomposition/survival-barriers.csv');write('comparison/survival-barriers.csv',survivor.groupby(['horizon','parent','clock','model','side','survival_eligible']).agg(n=('day','size'),brier=('brier','mean'),event_rate=('actual','mean'),p=('p','mean')).reset_index())
    fresh=read_csv(OUT/'scores/completed-filter-control.csv');rows=[]
    for (h,model),g in primary[primary.parent.eq('Gaussian_EGARCH')&primary.clock.eq('1815')].groupby(['horizon','model']):
        b=fresh[fresh.horizon.eq(h)].set_index('day');z=g.set_index('day').join(b[['rv_crps','endpoint_crps']],rsuffix='_fresh')
        diff=z.rv_crps_fresh-z.rv_crps;r=dict(horizon=h,parent='Gaussian_EGARCH',clock='1815',model=model,n=len(z),fresh_parent_crps=z.rv_crps_fresh.mean(),gain=diff.mean(),later_gain=diff[z.cohort.eq('later')].mean())
        for bl in [21,42]:r[f'low{bl}'],r[f'high{bl}']=ci(diff,bl)
        rows.append(r)
    write('comparison/completed-filter-deltas.csv',pd.DataFrame(rows))
    events=[]
    for h,g in primary[primary.model.eq('parent')&primary.parent.eq('Gaussian_EGARCH')&primary.clock.eq('1815')].groupby('horizon'):
        for side in ['negative','positive']:
            threshold=.02 if h==5 else .05;event=g.actual_return<-threshold if side=='negative' else g.actual_return>threshold;days=g.day[event].tolist();phase=[x for x in days if m.index.get_loc(x)%h==0];separated=[]
            for day in days:
                if not separated or m.index.get_loc(day)-m.index.get_loc(separated[-1])>=h:separated.append(day)
            events.append(dict(horizon=h,side=side,threshold=threshold,origins=len(g),positive_origins=int(event.sum()),phase0_nonoverlap_events=len(phase),greedy_h_session_separated_events=len(separated),event_days='|'.join(days)))
    write('comparison/extreme-event-episodes.csv',pd.DataFrame(events));print('SeparateA/B/C, phases, states andproper-score intervals saved',flush=True)

if __name__=='__main__':main()
