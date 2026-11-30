"""Cash-only future threshold attainment; isolates unpublished lag/closing reference issues."""
from .options import *
from .data import book
from .summaries import aggregate,paired

def run():
    d=load();b=book();hi=np.zeros(len(d));lo=np.zeros(len(d))
    for r in d[['case','day','duration','target_start_ns','start_price_label']].itertuples(index=False):
      start=int((r.target_start_ns-b[r.day]['start'])//60_000_000_000);raw=b[r.day]['ohlc'][start:start+int(r.duration)];hi[r.case]=np.log(raw[:,1].max()/r.start_price_label);lo[r.case]=np.log(raw[:,2].min()/r.start_price_label)
    a=read(OUT/'database/barrier-features.csv.gz');a['inherited_touch']=a.touch;z=np.load(OUT/'laws/HAR-atoms.npz');don=np.maximum(z['donors'],0);scale=z['scale'];lag=d.lag_log.to_numpy()[don]*scale[:,None];hp=hi[don]*scale[:,None]+lag;lp=lo[don]*scale[:,None]+lag;case=a.case.to_numpy(int);level=np.log(a.level/a.mark);prob=np.zeros(len(a));target_=np.zeros(len(a))
    for sign in [1,-1]:
      m=a.side.eq(sign).to_numpy();prob[m]=((hp if sign==1 else lp)[case[m]]*sign>=level[m].to_numpy()[:,None]*sign).mean(axis=1);target_[m]=((d.lag_log.to_numpy()[case[m]]+(hi if sign==1 else lo)[case[m]])*sign>=level[m].to_numpy()*sign)
    a['touch']=target_;a['HAR_touch']=prob;rows=[];states=[];base=['HAR_touch','side','distance','distance_square','distance_risk','round_distance','live_dte','iv_prev','IV_HAR_ratio','time_fraction','log_duration','gap','prefix_return']
    for kind,g in a.groupby('kind'):
      g=g[g.parent_valid].sort_values(['day','case','side']).reset_index(drop=True);days=sorted(g.day.unique());dates=g.i.to_numpy()
      for month in sorted({day[:7] for day in days if day>DEV_END}):
        first=min(day for day in days if day[:7]==month);past=[day for day in days if day<first][-252:];ii=np.flatnonzero(g.day.isin(past));jj=np.flatnonzero(g.day.str[:7].eq(month))
        if len(np.unique(dates[ii]))<40:continue
        for name,cols in [('HAR_distance_IV',base),('HAR_distance_IV_OI',base+FO),('HAR_empirical_touch',None)]:
          if cols:
            X=g[cols].to_numpy(float);p,st=logistic(X[ii],g.touch.iloc[ii].to_numpy()[:,None],dates[ii],X[jj]);p=np.clip(p[:,0],1e-6,1-1e-6);states.append(dict(month=month,kind=kind,model=name,columns=cols,training_rows_ids=ii,**st))
          else:p=g.HAR_touch.iloc[jj].to_numpy()
          q=g.iloc[jj][['case','day','clock','horizon','kind','side','source_day','expiry','touch','inherited_touch']].copy();q['model']=name;q['probability']=p;q['brier']=(p-q.touch)**2;pc=np.clip(p,1e-6,1-1e-6);q['logloss']=-(q.touch*np.log(pc)+(1-q.touch)*np.log1p(-pc));rows.append(q)
    out=pd.concat(rows,ignore_index=True);write('scores/strict-cash-barriers.csv.gz',out);write('evidence/strict-cash-barrier-summary.csv',aggregate(out,['kind','model']));p=[]
    for kind,q in out.groupby('kind'):
      q=q.groupby(['case','day','model']).brier.mean().reset_index()
      for ref in ['HAR_empirical_touch','HAR_distance_IV']:
        r=paired(q,'HAR_distance_IV_OI',ref,'brier');r['kind']=kind;p.append(r)
    write('evidence/strict-cash-barrier-paired.csv',pd.DataFrame(p));save('models/strict-cash-barrier-fits.json',states);save('secondary/strict-cash-barrier-receipt.json',dict(utc=now(),status='Secondary timing-definition sensitivity; not a new primary or post-outcome feature gate.',target='Any future CASH minute high/low attains the known outward mark-relative threshold. Excludes initial issue-price point, all already-elapsed/unpublished bars and official-close reconciliation; no first-crossing order claimed.',reference='Known buffered mark remains reference; the issue-to-mark lag is attached only to donor futurecash highs/lows. No credit for a level reached only in the unreported minute.',changed_labels=int(a.touch.ne(a.inherited_touch).sum()),rows=len(a),unchanged_original_V34_targets=True,new_sources=0,rawtarget_end='Actual session cash end; no post-session bar or target extension.'))
    print('Strictly future cash threshold barrier sensitivity complete; changed labels',int(a.touch.ne(a.inherited_touch).sum()),flush=True)

if __name__=='__main__':run()
