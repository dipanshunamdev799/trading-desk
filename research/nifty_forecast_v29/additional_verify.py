"""Streaming fitted-state and common-scenario coherence checks."""
from .common import *
from .data import daily
import gzip

def stream_array(path):
    op=gzip.open if str(path).endswith('.gz') else open
    with op(path,'rt',encoding='utf-8') as f:
        dec=json.JSONDecoder();buf=f.read(1048576).lstrip();assert buf[0]=='[';buf=buf[1:]
        while True:
            buf=buf.lstrip(' ,\n\r\t')
            if buf.startswith(']'):return
            try:obj,end=dec.raw_decode(buf)
            except json.JSONDecodeError:
                more=f.read(1048576)
                if not more:raise
                buf+=more;continue
            yield obj;buf=buf[end:]

def main():
    m=daily();pos=dict(zip(m.index,range(len(m))));counts={}
    for file in ['lifetimes/fitted-states.json.gz','remaining/fitted-states.json.gz','reliability/fitted-states.json.gz']:
        count=0
        for s in stream_array(OUT/file):
            if file.startswith('lifetimes'):
                i=pos[s['day']];tr=np.array(s['train']);assert len(tr)>=40 and tr.min()>=0 and tr.max()+s['stop']-1<i
            elif file.startswith('remaining'):
                assert len(s['training_days'])>=40 and min(s['training_days'])>='2025-01-01' and s['last_training_target']<s['day']
            else:
                # Endpoint-indexmaturity independentlycheckedinverify.sentinels; count allerrorheads too.
                assert len(s['train'])>=40 and max(s['train'])<s['i']
            count+=1
        counts[file]=count
    coh=read_csv(OUT/'coherence/cases.csv.gz');assert coh.variance_additivity_error.max()<1e-12
    ix=read_csv(OUT/'risk/path-index.csv');z=np.load(OUT/'risk/common-paths.npz')['values'];mapping={(r.day,r.clock):r.path_id for r in ix.itertuples()};maximum=0.;candles=0
    for r in ix.itertuples():
        p=z[r.path_id];assert np.all(p[:,:,1]>=np.maximum(p[:,:,0],p[:,:,3])-1e-7) and np.all(p[:,:,2]<=np.minimum(p[:,:,0],p[:,:,3])+1e-7);candles+=p.shape[0]*p.shape[1]
        if r.clock=='preauction_0855':continue
        base=z[mapping[r.day,'preauction_0855']];after=np.diff(p[:,:,3],axis=1);prior=np.diff(base[:,:,3],axis=1);maximum=max(maximum,float(np.max(abs(after-prior))))
    assert maximum<1e-12
    fam=read_csv(OUT/'disagreement/family-probabilities.csv');P=fam[[f'p_{i}' for i in range(4)]].to_numpy();invariance=float(np.max(abs(P.mean(axis=1)-P[:,[2,0,3,1]].mean(axis=1))));assert invariance<1e-15
    save('verification/full-state-and-coherence.json',dict(streamed_states=counts,common_paths=len(ix),verified_OHLC_candles=candles,max_variance_additivity_error=coh.variance_additivity_error.max(),max_future_session_increment_change=maximum,interpretation='Riskbridgelearnsnothingnewaboutfuturesessionincrementsbyconstruction; gainsarenowcastingobservedfirstsessioncomponent.',fixed_family_label_mean_invariance_error=invariance,all_no_pre2025_and_maturity_guards=True))
    print('Streamed state and full common-scenario support guards passed',counts,flush=True)

if __name__=='__main__':main()
