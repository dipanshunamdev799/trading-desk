"""Explicit late control for known first-day gap information, not a new signal."""
import joblib
from .common import *
from .laws import Law,load,piece,score,store
from .database import load as observations
from .generate import simulate,common_random
from research.nifty_forecast_v24.evidence import block_intervals

def main():
    if (OUT/'gap-controls/cases.csv.gz').exists():raise RuntimeError('Preserve completed known-gap supplement')
    save('gap-controls/registration-amendment.json',dict(registered_before_supplement_utc=now(),parent_hypotheses=['H01','H07'],
        reason='Main six-feature daily head excludes current GIFT even on the first day. Required same-morning-gap attribution needs an informed total-day control. Existing native component heads already supply prequential gap/session means with9as-of inputs. Their sum is the equivalent same-penalty total-return Ridge by linearity. Treat as a late exposed control, not an independently preregistered new signal.',
        mechanisms=['known_first_day_gap_and_session_then_zero_GJR','known_first_day_gap_and_session_then_ridge_GJR'],
        future='Only initial observed/preauction GIFT information is used. No subsequently observed future GIFT/global/positioning/corporate information is inserted.',
        identity='V16/V17 already tested gap/session decomposition. This supplement attributes information, it does not claim decomposition novelty. Core33primary laws andH11 four-mechanism null family remain unchanged.'))
    f=observations();prep=joblib.load(OUT/'models/preparation.joblib');states=prep['states'];pos={d:i for i,d in enumerate(f.index)}
    components=pd.read_csv(OUT/'daily/component-cases.csv.gz');components=components[components.clock.eq('native_0910')&components.model.eq('regularized_location')]
    book=load('daily/component-laws.npz')
    def location(day,target):
        row=components[components.day.eq(day)&components.target_type.eq(target)].iloc[0];law=piece(book,int(row.law))
        return float(law.weights@np.log1p(law.atoms))
    daily=[];daily_laws=[];grid=np.asarray(__import__('scipy').stats.norm.ppf((np.arange(513)+.5)/513))
    for i,s in states.items():
        day=f.index[i];gap=location(day,'overnight');regular=location(day,'regular_session');total=gap+regular
        for model,mu,target in [('total_gap_informed',total,float(f.daily_log.iloc[i])),('gap_adjusted_component_location',regular,float(f.daily_log.iloc[i]-gap))]:
            law=Law.build(np.expm1(mu+s['sigma']*grid));daily.append(dict(day=day,model=model,target_type='daily_log' if model=='total_gap_informed' else 'daily_log_minus_predicted_gap',
                clock='native_0910',law=len(daily_laws),mu_gap=gap,mu_session=regular,**score(law,float(np.expm1(target)),1)));daily_laws.append(law)
    write('gap-controls/daily-cases.csv.gz',pd.DataFrame(daily));store('gap-controls/daily-laws.npz',daily_laws)
    reference=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');reference=reference[reference.model.isin(['V23_distribution','V23_sign'])]
    rows=[];laws=[];recipes=[]
    for day in sorted(reference.day.unique()):
        i=pos[day];s=states[i];gap=location(day,'overnight');regular=location(day,'regular_session');total=gap+regular
        for base in ['zero_gjr_student','ridge_gjr_student']:
            path,recipe=simulate(s,f,i,base);path=path.astype(float)
            old_mu=0. if base=='zero_gjr_student' else s['mu'];gap_shift=gap-recipe['gap_beta']*old_mu;total_shift=total-old_mu
            first=path[:,0].copy();u=first[:,1]-np.maximum(first[:,0],first[:,3]);d=np.minimum(first[:,0],first[:,3])-first[:,2]
            path[:,0,0]+=gap_shift;path[:,0,3]+=total_shift
            path[:,0,1]=np.maximum(path[:,0,0],path[:,0,3])+u;path[:,0,2]=np.minimum(path[:,0,0],path[:,0,3])-d
            path[:,1:,:]+=total_shift;path=path.astype(np.float32)
            recipes.append(dict(day=day,base=base,mu_gap=gap,mu_session=regular,gap_shift=gap_shift,total_shift=total_shift,
                seed=recipe['seed'],base_path_sha256=recipe['path_sha256'],adjusted_path_sha256=hashlib.sha256(path.tobytes()).hexdigest(),
                conditional_scale='GJR updates depend on return-minus-conditional-mean; unchangedinnovations imply identical futurevariancepath under the one-day mean adjustment. Futureconditionalmean heldasbase model.'))
            for r in reference[reference.day.eq(day)].itertuples():
                h=int(r.horizon);law=Law.build(np.expm1(path[:,h-1,3].astype(float)))
                rows.append(dict(day=day,horizon=h,target=r.target,cohort=r.cohort,clock='native_0910',model='first_gap_then_'+base,law=len(laws),
                    classification='late known-initial-information diagnostic; originalprimaryfamilyunchanged',**score(law,float(r.actual),h)));laws.append(law)
    write('gap-controls/cases.csv.gz',pd.DataFrame(rows));store('gap-controls/laws.npz',laws);save('gap-controls/path-recipes.json',recipes)
    new=pd.DataFrame(rows);bench=pd.read_csv(OUT/'primary/cases.csv.gz');direct=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');all_=pd.concat([new,bench,direct]);intervals=[]
    for h in [5,21]:
        g=all_[all_.horizon.eq(h)]
        for metric in ['brier','crps']:
            m=g.pivot(index='day',columns='model',values=metric).sort_index()
            refs=['zero_gjr_student','ridge_gjr_student','V23_direction' if h==5 else 'V23_sign']
            for ref in refs:
                names=list(new.model.unique());delta=m[ref].to_numpy()[:,None]-m[names].to_numpy()
                for block in [21,42]:
                    ci=block_intervals(delta,block,SEED+h+block+915);ci['horizon']=h;ci['model']=names;ci['reference']=ref;ci['metric']=metric;intervals.append(ci)
    write('gap-controls/paired-intervals.csv',pd.concat(intervals,ignore_index=True))
    print('Known-initial-gap supplement:',len(rows),'horizon laws;',len(daily),'daily diagnostic laws; nofutureGIFT.',flush=True)

if __name__=='__main__':main()
