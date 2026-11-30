"""Sign-preserving economic magnitude corrections on strongest endpoint-distribution parents."""
import numpy as np,pandas as pd
from .study_20261130 import *
from .endpoint_20261130 import transform
from research.nifty_forecast_v24.laws import Law,score


def main():
    if (OUT/'magnitude/cases.csv.gz').exists():raise RuntimeError('Preserve completed magnitude run')
    F=pd.read_csv(OUT/'database/features.csv',index_col=0)
    original=pd.read_csv(V26/'reproduction/endpoint-cases.csv.gz')
    z=np.load(V26/'reproduction/endpoint-laws.npz');a,w,o=z['atoms'],z['weights'],z['offsets']
    rows=[];parents=[];states=[]
    for h,parent in [(5,'V25_direct75_VAR25'),(21,'V24_StudentGJR_sign_path')]:
        e=original[original.horizon.eq(h)&original.model.eq(parent)].sort_values('day').reset_index(drop=True)
        laws=[Law(a[o[k]:o[k+1]],w[o[k]:o[k+1]]) for k in e.law];start=len(parents);parents+=laws
        cneg=np.array([float(-(l.weights[l.atoms<0]@l.atoms[l.atoms<0])/l.weights[l.atoms<0].sum()) for l in laws])
        cpos=np.array([float(l.weights[l.atoms>0]@l.atoms[l.atoms>0]/l.weights[l.atoms>0].sum()) for l in laws])
        y=e.actual.to_numpy();ratio=np.abs(y)/np.where(y<0,cneg,cpos)
        mature=e.mature_ns.to_numpy();issued=e.issue_ns.to_numpy()
        for arm in ['mag_parent','mag_bias','mag_symmetric_vol','mag_economic','mag_economic_delayed5','mag_random_interaction']:
            columns=[] if arm in ['mag_parent','mag_bias'] else ['log_daily_sigma','iv'] if arm=='mag_symmetric_vol' else ['oil_fx_product','risk_disagreement']
            ff=F.shift(5) if arm=='mag_economic_delayed5' else F
            X=ff.reindex(e.day)[columns].to_numpy()
            if arm=='mag_random_interaction':X=X*np.random.default_rng(SEED+h).choice([-1,1],size=X.shape)
            for i,c in enumerate(e.itertuples()):
                tr=np.flatnonzero((mature<issued[i])&(issued<issued[i]))[-252:];kn=kp=1.
                if len(tr)>=40 and arm!='mag_parent':
                    values=[]
                    masks=[np.ones(len(y),bool)] if arm=='mag_symmetric_vol' else [y<0,y>0]
                    for mask in masks:
                        tt=tr[mask[tr]]
                        if len(tt)<20:values.append(1.);continue
                        zz,q,tf=transform(X[tt],X[i]);A=np.c_[np.ones(len(tt)),zz]
                        b=np.linalg.solve(A.T@A+125*np.eye(A.shape[1]),A.T@(ratio[tt]-1.))
                        k=float(np.clip(1+.5*np.r_[1.,q]@b,.8,1.25));values.append(k)
                        states.append(dict(day=c.day,horizon=h,model=arm,side=len(values)-1,coef=b,transform=tf,n_train=len(tt)))
                    kn=values[0];kp=values[-1]
                law=Law.build(np.where(laws[i].atoms<0,laws[i].atoms*kn,laws[i].atoms*kp),laws[i].weights)
                assert abs(law.positive()-laws[i].positive())<1e-12
                rows.append(dict(day=c.day,horizon=h,cohort=c.cohort,model=arm,parent_model=parent,parent_law=start+i,k_negative=kn,k_positive=kp,**score(law,float(c.actual),h)))
        print('Magnitude fits done',h,flush=True)
    write('magnitude/cases.csv.gz',pd.DataFrame(rows));save('magnitude/fitted-states.json',states)
    sizes=[len(l.atoms) for l in parents]
    np.savez_compressed(target('magnitude/parent-laws.npz'),atoms=np.concatenate([l.atoms for l in parents]),weights=np.concatenate([l.weights for l in parents]),offsets=np.r_[0,np.cumsum(sizes)])
    save('magnitude/law-definition.json',dict(atoms='parent atoms multiplied by k_negative below zero and k_positive above zero; zero unchanged; original weights',direction='Exactly invariant',fit='Level ratio relative to own parent conditional magnitude; ridge125 toward1, half-shrink, clip[.8,1.25]; fully matured earlier labels only',no_promotion=True))


if __name__=='__main__':main()
