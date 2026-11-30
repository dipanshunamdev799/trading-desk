"""Marginal event forecasts: distinct from a coherent joint path law."""
import joblib
from .common import *
from .database import eligible,GROUPS
from .geometry import events
from .models import ridge_fit,apply

def label_matrix(d):
    names=None;rows={};elig={}
    for i in np.flatnonzero(d['valid']):
        tr=eligible(d,i);cut=float(np.quantile(d['geometry']['rv'][tr],.75)) if len(tr)>=20 else np.nan
        g={k:v[i:i+1] for k,v in d['geometry'].items()};ev=events(g,d['h'],d['anchor'][i],cut)
        names=list(ev);row=np.array([float(ev[k][0]) for k in names]);ok=np.ones(len(names),bool)
        for name in ['high_state','enter_high','persist_high']:
            if not np.isfinite(cut):ok[names.index(name)]=False
        ok[names.index('enter_high')]&=d['anchor'][i]<cut;ok[names.index('persist_high')]&=d['anchor'][i]>=cut
        rows[i]=row;elig[i]=ok
    y=np.full((len(d['days']),len(names)),np.nan)
    for i,row in rows.items():y[i]=np.where(elig[i],row,np.nan)
    return names,y

def main():
    if (OUT/'events/cases.csv.gz').exists():raise RuntimeError('Preserve event study')
    data=joblib.load(OUT/'database/preparation.joblib')['datasets'];refs=pd.read_csv(OUT/'reproduction/endpoint-cases.csv.gz');refs=refs[(refs.horizon.eq(5)&refs.model.eq('V23_direction'))|(refs.horizon.eq(21)&refs.model.eq('V23_sign'))];rows=[];fits=[]
    for h,d in data.items():
        names,y=label_matrix(d)
        for r in refs[refs.horizon.eq(h)].itertuples():
            i=list(d['days']).index(r.day);tr=eligible(d,i)
            for k,name in enumerate(names):
                if not np.isfinite(y[i,k]):continue
                ix=tr[np.isfinite(y[tr,k])];base=float((1+y[ix,k].sum())/(len(ix)+2))
                for model,cols in [('frequency',None),('volatility',GROUPS['volatility']),('momentum',GROUPS['momentum']),('joint',GROUPS['joint'])]:
                    m=None;p=base
                    if cols is not None and len(ix)>=34:
                        m=ridge_fit(d['x'][ix][:,cols],y[ix,k]-base);p=float(np.clip(base+.5*apply(m,d['x'][i,cols]),.02,.98))
                    prob=np.clip(p,EPS,1-EPS);actual=y[i,k]
                    rows.append(dict(day=r.day,horizon=h,target=r.target,cohort=r.cohort,clock='native_0910',event=name,model=model,p=p,actual=actual,n_train=len(ix),active=m is not None,brier=(p-actual)**2,log_loss=float(-actual*np.log(prob)-(1-actual)*np.log1p(-prob))))
                    if m is not None:fits.append(dict(day=r.day,horizon=h,event=name,model=model,training=ix,columns=cols,parameters=m))
        print('Marginal persistence/transition models complete:',h,flush=True)
    write('events/cases.csv.gz',pd.DataFrame(rows))
    import gzip
    (OUT/'events').mkdir(exist_ok=True)
    with gzip.open(OUT/'events/fitted-states.json.gz','wt') as z:json.dump(clean(fits),z)
    save('events/contract.json',dict(recorded_at_utc=now(),models=['frequency','volatility','momentum','joint'],definitions='Fixed registrationevents; highstatecutorigin-specific75thpercentileofpreviouslymaturedfutureRV, notfullsamplecut. Entry/persistence scoredonlyinitiallyeligibleoriginriskstates. Trainingeachsuchbinarylabel usesitsownhistoricalcut/eligibility.',fitting='Origin-onlyRidge125,half-shrunkconditionalfrequencyoffset,clip.02..98;min34eligiblematuredlabels;Beta1,1frequencyfallback. Same information families across eventmodels; nohyperparametersearch.',joint='Marginal probabilities do not bythemselves define a coherentjointOHLC law and are not substituted for jointpath eventprojections.'))
if __name__=='__main__':main()
