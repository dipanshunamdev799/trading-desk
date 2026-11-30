"""Falsification: unchanged Gaussian filter consumes the now-completed current day.
Not an archived issue; exact protected-process continuation at18:15, with old
parameter/donor library held fixed. Added control cannot create a new winner.
"""
from .common import *
from .database import simulator,random22
from .evaluate import metrics,actualC
from research.nifty_forecast_v27.forensics import center_mu,normal_filter,NORMAL_ABS
import copy,joblib

def main():
    sim,_=simulator();frame=joblib.load(V26/'database/preparation.joblib')['frame'];states=joblib.load(V25/'models/preparation.joblib')['states'];fits=json.loads((V26/'transitions/gaussian-monthly-fits.json').read_text());pop=read_csv(OUT/'database/original-populations.csv');rows=[];receipts=[]
    for num,day in enumerate(sorted(pop.day.unique())):
        i=frame.index.get_loc(day);G=fits[day[:7]]['parameters'];start=fits[day[:7]]['training'][0];v=float(normal_filter(100*frame.daily_log.to_numpy()[int(start):i+1],G,G['initial'])[-1])/1e4;ss=copy.deepcopy(states[i]);ss['process']['egarch']=dict(mu=center_mu(G,NORMAL_ABS),alpha=G['alpha'],beta=G['beta'],leverage=G['leverage'],next_variance=v)
        rp=random22(i);shift={k:np.concatenate([rp[k][:,1:],rp[k][:,-1:]],axis=1) if isinstance(rp[k],np.ndarray) else rp[k] for k in rp};p,_=sim(ss,frame,i,'V30_Gaussian',random=shift);p=p[:,:21].astype(float)
        receipts.append(dict(day=day,source_available_ns=stamp(day,'18:00'),decision_ns=stamp(day,'18:15'),conditional_variance=v,source_current_return=float(frame.daily_log.iloc[i]),parameters_month=day[:7],path_sha256=hashlib.sha256(p.tobytes()).hexdigest()))
        for h in [5,21]:
            q=pop[pop.day.eq(day)&pop.horizon.eq(h)]
            if not len(q) or i+h>=len(frame):continue
            anchor=float(np.sqrt(252*np.mean(frame.daily_log.iloc[i-h+1:i+1].to_numpy()**2)));sc,_=metrics(p,actualC(frame,i,h),h,np.full(len(p),1/len(p)),anchor)
            rows.append(dict(day=day,horizon=h,parent='Gaussian_EGARCH',clock='1815',model='completed_Gaussian_filter',problem='C',cohort=q.cohort.iloc[0],**sc))
        if (num+1)%80==0:print('Completed Gaussian filter controls',num+1,flush=True)
    write('scores/completed-filter-control.csv',pd.DataFrame(rows));write('models/completed-filter-receipts.csv',pd.DataFrame(receipts));save('verification/completed-filter-control-definition.json',dict(added_as='Strongbaselinefalsification, notnewselectedmodel',training='No newparameter fitting; Gaussianparameters unchanged; filter includescurrentcompletedreturnonlyat18:15; originaldonorsfixed',innovation='Usefuturecolumn1..21oforiginal22commonpanel; unscoredextra22ndduplicatedonlytofillunusedsimulatorcell',availability='Currentcash/HFassumedcomplete18:00;15:00maynotusethiscontrol',replay='Exactprotectedprocesscontinuation, notanarchivedissuedlaw; separatelylabeled',candidate_rule='Any18:15improvementmustalsosurvivethisstrongercontrol; cannotqualifyonlybybeatingstale morningstate'))

if __name__=='__main__':main()
