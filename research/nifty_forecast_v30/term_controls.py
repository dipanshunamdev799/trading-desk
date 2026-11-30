from .common import *
from .models import *
from .evaluate import metrics,actualC

def main():
    m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');r=m.daily_log.to_numpy();rows=[];bands=[];fits=[];f=read_csv(OUT/'database/clock-snapshots.csv.gz')
    for day in sorted(pop.day.unique()):
        i=m.index.get_loc(day);bank=np.load(OUT/'parents'/f'{day}.npz')
        for clock in PRIMARY_CLOCKS:
            ff=f[f.day.eq(day)&f.clock.eq(clock)].iloc[0]
            if not ff.available:continue
            last=i-21 if clock=='1815' else i-22;tr=np.arange(max(1,last-251),last+1);history=np.array([r[j+1:j+22]**2 for j in tr]);profile=history.mean(axis=0) if len(tr)>=40 else np.ones(21);profile/=profile.mean()
            fits.append(dict(day=day,clock=clock,training_days=m.index[tr].tolist(),last_label_day=m.index[tr[-1]+21] if len(tr) else None,historical_profile=profile,fallback=len(tr)<40))
            for parent in PARENTS:
                base=future(bank[parent]);inc=increments(base);rv=np.mean(inc[:,:,3]**2,axis=0);total=rv.mean()
                for name,targetprofile in [('constant_variance',np.ones(21)),('historical_term_structure',profile)]:
                    path=accumulate(inc*np.sqrt(total*targetprofile/np.maximum(rv,1e-12))[None,:,None]);path,w,_=weights_for_signs(base,path)
                    if name=='historical_term_structure' and len(tr)<40:path=base;w=np.full(len(base),1/len(base))
                    newvar=float(w@np.mean(increments(path)[:,:,3]**2,axis=1));path=accumulate(increments(path)*np.sqrt(total/newvar));rr=increments(path)[:,:,3]
                    for h in [5,21]:
                        co=pop[pop.day.eq(day)&pop.horizon.eq(h)]
                        if not len(co) or i+h>=len(m):continue
                        anchor=float(np.sqrt(252*np.mean(r[(i-h+1 if clock=='1815' else i-h):(i+1 if clock=='1815' else i)]**2)));sc,_=metrics(path,actualC(m,i,h),h,w,anchor);rows.append(dict(day=day,horizon=h,parent=parent,clock=clock,model=name,cohort=co.cohort.iloc[0],**sc))
                    for a,b in [(0,1),(1,2),(2,3),(3,5),(5,10),(10,15),(15,21)]:
                        if i+b>=len(m):continue
                        mean=float(w@np.mean(rr[:,a:b]**2,axis=1));truth=np.mean(r[i+1+a:i+1+b]**2);q=truth/max(mean,1e-12);bands.append(dict(day=day,parent=parent,clock=clock,model=name,first=a+1,last=b,variance_mean=252*mean,actual_variance=252*truth,qlike=q-np.log(max(q,1e-12))-1))
    write('scores/term-controls-C.csv.gz',pd.DataFrame(rows));write('scores/term-controls-bands.csv',pd.DataFrame(bands));save('models/historical-term-control-states.json',fits);save('verification/term-control-definition.json',dict(meaning='Allocation-onlycontrols: retainparent21sessionexpectedvariancebudget, changeprofile only, preserveparent5/21jointsignmasses; finalgloballypositive normalizationdoesnotchangesign.',historical='Prior252matured2025+ future21vectors; >=40 elseparentfallback; noadditionalmodelsearch',constant='Flatmeanvariance overfuture21sessions, sameoriginalriskbudget; notanoption-basedforecast',primary_status='Falsificationcontrols, notnewprimaryhypotheses'))
    print('Constant/historicalriskbudgetcontrols complete',flush=True)

if __name__=='__main__':main()
