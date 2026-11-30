from .common import *
from .maths import *
from research.nifty_forecast_v29.fit import transform,linear

CELLS=[('Gaussian_EGARCH','1500',True),('raw_IV','1500',True),('refreshed_Gaussian','1815',True),('raw_IV','1815',True),('Gaussian_EGARCH','1815',False)]
MODES=['sign_only','mean_sign','budget']

def train_predict(X,y,ends,decisions,valid,days,record=False):
    pred=np.zeros(len(y));hist=np.zeros(len(y));roll=np.zeros(len(y));counts=np.zeros(len(y),int);fits=[]
    for j in range(len(y)):
      tr=np.flatnonzero(valid&np.isfinite(y)&(ends<decisions[j])&(days<days[j]))[-252:];counts[j]=len(tr)
      if len(tr)<40 or not valid[j]:continue
      A,q,tf=transform(X[tr],X[j]);b=linear(A,y[tr],125);pred[j]=float(q@b);hist[j]=float(np.mean(y[tr]));roll[j]=float(np.mean(y[tr][-60:]))
      if record:fits.append(dict(index=j,day=days[j],training_indices=tr,training_days=days[tr],last_label_ns=int(ends[tr].max()),decision_ns=int(decisions[j]),parameters=b,transform=tf,prediction=pred[j]))
    return pred,hist,roll,counts,fits

def main():
    assert (OUT/'replay/complete.json').exists();assert not (OUT/'models/designs.npz').exists()
    m=read_csv(OUT/'database/daily.csv',index_col=0);f=read_csv(OUT/'database/clock-snapshots.csv.gz');pop=read_csv(OUT/'database/original-populations.csv');days=np.array(sorted(pop.day.unique()));r=m.daily_log.to_numpy();arrays={'days':days};allfits=[];metadata=[];directions=[]
    for parent,clock,primary in CELLS:
      F=f[f.clock.eq(clock)].set_index('day').reindex(days);valid=F.available.fillna(False).to_numpy(bool);X=[];y=[];ends=[];stats=[]
      for j,day in enumerate(days):
        i=m.index.get_loc(day);past=r[max(1,i-21):i];balance=np.sum(np.minimum(past,0)**2)/max(np.sum(past**2),1e-15)-.5;shock=np.sign(F.known_move.iloc[j])*F.known_move.iloc[j]**2/max(F.trailing_sigma.iloc[j]**2,1e-8);X.append([balance,np.clip(shock,-4,4),m.iv_skew.loc[day]])
        p=np.load(OUT/'parents'/f'{day}.npz')[parent];a=supports(p,21);parent_share=np.mean(a['downvar']/np.maximum(a['variance'],1e-15));rr=r[i+1:i+22];y.append(np.sum(np.minimum(rr,0)**2)/max(np.sum(rr**2),1e-15)-parent_share if len(rr)==21 else np.nan);ends.append(stamp(m.index[i+21],'18:00') if i+21<len(m) else np.iinfo(np.int64).max)
        sl=[];tt={}
        for mode in MODES:
          t,note=direction(p,mode);tt[mode]=t;sl.append(note['slope']);directions.append(dict(day=day,parent=parent,clock=clock,mode=mode,**note))
        stats.append(sl)
        # Same parent at two clocks shares the identical constraint directions.
        name='directions/'+day+'-'+parent+'.npz'
        if not (OUT/name).exists():np.savez_compressed(target(name),**tt)
      X=np.array(X);y=np.array(y);ends=np.array(ends,np.int64);dec=F.decision_ns.to_numpy(np.int64);pr,hi,ro,count,fi=train_predict(X,y,ends,dec,valid,days,True);key=parent+'|'+clock
      for name,a in [('X',X),('y',y),('ends',ends),('decisions',dec),('valid',valid),('prediction',pr),('history',hi),('rolling',ro),('count',count),('slopes',np.array(stats))]:arrays[key+'|'+name]=a
      for q in fi:allfits.append(dict(parent=parent,clock=clock,**q))
      for j,day in enumerate(days):metadata.append(dict(day=day,parent=parent,clock=clock,primary=primary,available=valid[j],n_train=count[j],prediction=pr[j],history=hi[j],rolling=ro[j],last_feature_completed_day=m.index[m.index.get_loc(day)-1],source_last_bar_ns=int(F.last_bar_close_ns.iloc[j]) if np.isfinite(F.last_bar_close_ns.iloc[j]) else 0,decision_ns=int(dec[j])))
    np.savez_compressed(target('models/designs.npz'),**arrays);write('models/parameters.csv',pd.DataFrame(metadata));write('verification/projection-directions.csv',pd.DataFrame(directions));save('models/fitted-states.json',allfits);print('V31 frozen heads',len(allfits),flush=True)

if __name__=='__main__':main()
