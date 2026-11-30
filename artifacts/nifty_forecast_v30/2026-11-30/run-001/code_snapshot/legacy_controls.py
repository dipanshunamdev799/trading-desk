"""Unchanged Student, no-leverage and constant-state controls: exposed methods."""
from .common import *
from .models import future
from .database import simulator,random22
from .evaluate import metrics,actualC
from research.nifty_forecast_v27.forensics import center_mu,normal_filter,NORMAL_ABS
import joblib,copy

def main():
    frame=joblib.load(V26/'database/preparation.joblib')['frame'];states=joblib.load(V25/'models/preparation.joblib')['states'];fits=json.loads((V26/'transitions/gaussian-monthly-fits.json').read_text());pop=read_csv(OUT/'database/original-populations.csv');F=read_csv(OUT/'database/clock-snapshots.csv.gz');sim,_=simulator();hashes=read_csv(V28/'risk/path-hashes.csv').set_index(['day','model']).path_sha256.to_dict();rows=[];receipts=[]
    for num,day in enumerate(sorted(pop.day.unique())):
        i=frame.index.get_loc(day);G=fits[day[:7]]['parameters'];v=float(normal_filter(100*frame.daily_log.to_numpy()[int(fits[day[:7]]['training'][0]):i],G,G['initial'])[-1])/1e4;st=copy.deepcopy(states[i]);st['process']['egarch']=dict(mu=center_mu(G,NORMAL_ABS),alpha=G['alpha'],beta=G['beta'],leverage=G['leverage'],next_variance=v);bank=np.load(OUT/'parents'/f'{day}.npz');paths={'Student_EGARCH':bank['Student_EGARCH'],'Student_GJR':bank['Student_GJR']}
        for name,changes in [('NO_LEVERAGE_exposed_ablation',dict(leverage=0.)),('constant_persistent_state',dict(beta=1-1e-12,alpha=0.,leverage=0.))]:
            s=copy.deepcopy(st);s['process']['egarch'].update(changes);p,_=sim(s,frame,i,'V30_Gaussian',random=random22(i));digest=hashlib.sha256(np.ascontiguousarray(p[:,:21]).tobytes()).hexdigest();assert digest==hashes[day,name];paths[name]=p;receipts.append(dict(day=day,model=name,prefix21_sha256=digest,exact_prior_hash=True))
        for clock in ['1500','1815']:
            if not F[F.day.eq(day)&F.clock.eq(clock)].available.iloc[0]:continue
            for model,p in paths.items():
                p=future(p)
                for h in [5,21]:
                    co=pop[pop.day.eq(day)&pop.horizon.eq(h)]
                    if not len(co) or i+h>=len(frame):continue
                    anchor=float(np.sqrt(252*np.mean(frame.daily_log.iloc[(i-h+1 if clock=='1815' else i-h):(i+1 if clock=='1815' else i)].to_numpy()**2)));sc,_=metrics(p,actualC(frame,i,h),h,np.full(len(p),1/len(p)),anchor);rows.append(dict(day=day,horizon=h,parent=model,clock=clock,model='unchanged_exposed_control',cohort=co.cohort.iloc[0],**sc))
    d=pd.DataFrame(rows);write('scores/exposed-controls-C.csv.gz',d);write('comparison/exposed-controls-C.csv',d.groupby(['horizon','parent','clock']).agg(n=('day','size'),rv_crps=('rv_crps','mean'),qlike=('qlike','mean'),rv_cover80=('rv_cover80','mean'),endpoint_crps=('endpoint_crps','mean')).reset_index());write('verification/exposed-control-hashes.csv',pd.DataFrame(receipts));save('audit/empirical-parent-target-blocker.json',dict(protected_empirical='V25direct/VARmixture andV23/V26directendpointlawsaredefinedontheoriginalAendpoint; theydonotsupplyanexact22sessionjointlawforC. PreservedasA references, neverrelabelledasC.',no_leverage='Knownexposedablation; newCscoreisnewtargetevaluation, notanewmethodorselectedcandidate',constant='Knownfixedlatentvariancecontrol, exactoriginalprefixhash; separatefromflatmean-profiletermcontrol',new_primary_hypotheses=0))
    print('ExactexposedStudent/no-leverage/constant controls complete',flush=True)

if __name__=='__main__':main()
