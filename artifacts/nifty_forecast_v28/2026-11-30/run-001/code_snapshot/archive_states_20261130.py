"""Complete fitted-state provenance without altering any scored forecast."""
import numpy as np,pandas as pd
from .study_20261130 import *
from .endpoint_20261130 import ARMS,parent_data,transform,BASE,GROUPS


def main():
    if (OUT/'verification/location-state-replay.json').exists():raise RuntimeError('Preserve completed state audit')
    cases=pd.read_csv(OUT/'endpoints/cases.csv.gz');states=read('endpoints/fitted-states.json')
    expected=[]
    for h in (5,21):
        for arm in ARMS:
            if arm=='parent':continue
            q=cases[cases.horizon.eq(h)&cases.model.eq(arm)&cases.n_train.ge(40)].sort_values('day')
            expected.extend((h,r.day,arm) for r in q.itertuples())
    assert len(expected)==len(states)
    before=sha(OUT/'endpoints/fitted-states.json')
    for s,(h,day,arm) in zip(states,expected):
        assert s['day']==day and s['arm']==arm
        s['horizon']=h
        assert s['latest_mature_ns']<pd.Timestamp(day+' 08:55:00+05:30').tz_convert('UTC').value
    save('endpoints/fitted-states.json',states)
    F=pd.read_csv(OUT/'database/features.csv',index_col=0);saved=[];maximum=0.
    for h in (5,21):
        e,laws=parent_data(h);y=np.log1p(e.actual.to_numpy())-np.array([float(l.weights@np.log1p(l.atoms)) for l in laws]);mature=e.mature_ns.to_numpy();issue=e.issue_ns.to_numpy()
        for name,cols in [('location_bias',[]),('location_common',BASE),('location_economic',BASE+sorted(set(sum(GROUPS.values(),[]))))]:
            X=F.reindex(e.day)[cols].to_numpy();ref=cases[cases.horizon.eq(h)&cases.model.eq(name)].set_index('day')
            for i,c in enumerate(e.itertuples()):
                tr=np.flatnonzero((mature<issue[i])&(issue<issue[i]))[-252:]
                if len(tr)<40:continue
                z,q,tf=transform(X[tr],X[i]);A=np.c_[np.ones(len(tr)),z];beta=np.linalg.solve(A.T@A+125*np.eye(A.shape[1]),A.T@y[tr]);delta=float(np.clip(.5*np.r_[1.,q]@beta,-.02 if h==5 else -.05,.02 if h==5 else .05))
                err=abs(delta-ref.at[c.day,'parameter']);maximum=max(maximum,err);assert err<1e-12
                saved.append(dict(day=c.day,horizon=h,model=name,parameters=beta,transform=tf,training_days=e.day.iloc[tr].tolist(),latest_mature_ns=int(mature[tr].max()),delta=delta))
    save('endpoints/location-fitted-states.json',saved)
    save('verification/location-state-replay.json',dict(verified_at_utc=now(),sign_states_horizon_annotated=len(states),sign_state_json_before_annotation_sha256=before,numeric_forecasts_changed=False,location_states_replayed=len(saved),maximum_log_shift_difference=maximum,source_metadata='Original saved sign states omitted an explicit horizon field; identity matched positionally to every day/arm/active case before adding it. No parameter changed. Location coefficients were replayed and matched the existing law shifts, not reselected.'))
    print('Archived state identities and location coefficients; forecasts unchanged',flush=True)


if __name__=='__main__':main()
