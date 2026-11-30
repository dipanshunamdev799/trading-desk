"""Explicit initial-prefix recovery targets, separate from any-window dip recovery."""
import joblib
from .common import *
from .models import fit_weights

def labels(d,ids):
    h=d['h'];k=max(1,min(5,h//3));first=d['paths'][ids,k-1,3];last=d['paths'][ids,h-1,3];cut=.5*d['anchor'][ids]*np.sqrt(h/252)
    return dict(initial_negative_recovery=(first<=-cut)&(last>=0),initial_positive_reversal=(first>=cut)&(last<=0))
def main():
    if (OUT/'initial-recovery/cases.csv.gz').exists():raise RuntimeError('Preserve completed initial-recovery control')
    save('initial-recovery/registration-amendment.json',dict(recorded_before_target_forecasts_utc=now(),hypothesis='H05',reason='Existing registered recovery event is an any-window dip followed by nonnegativeendpoint. Explicit initial qualifier requires a separate category; do not relabel the oldevent or silently change frozenH10.',definition='Initialprefix length=max(1,min(5,h//3)):one sessionweekly,five monthly. Initialnegativeprefix<=−0.5*originRMS*sqrt(h/252) thenendpoint>=0; positiveprefix>=+threshold thenendpoint<=0 isreversal. Fixed before computing these targetforecast scores.',scope='Late exposed target-completeness control,not an additionalprimaryhypothesis or claimedH10covered family.'))
    data=joblib.load(OUT/'database/preparation.joblib')['datasets'];r=pd.read_csv(OUT/'reproduction/endpoint-cases.csv.gz');rows=[]
    for h,d in data.items():
        refs=r[r.horizon.eq(h)&r.model.eq('V23_direction' if h==5 else 'V23_sign')]
        for q in refs.itertuples():
            i=list(d['days']).index(q.day);tr,weights,fit=fit_weights(d,i);truth=labels(d,np.array([i]));past=labels(d,tr)
            for model in ['unconditional','volatility','momentum','joint','tilt']:
                for event,y in past.items():
                    p=float(weights[model]@y);actual=bool(truth[event][0]);z=np.clip(p,EPS,1-EPS)
                    rows.append(dict(day=q.day,horizon=h,target=q.target,cohort=q.cohort,event=event,model=model,n_train=len(tr),p=p,actual=actual,brier=(p-actual)**2,log_loss=float(-np.log(z if actual else 1-z))))
    write('initial-recovery/cases.csv.gz',pd.DataFrame(rows));print('Explicitinitialrecovery/reversal:',len(rows),'probabilityforecasts.',flush=True)
if __name__=='__main__':main()
