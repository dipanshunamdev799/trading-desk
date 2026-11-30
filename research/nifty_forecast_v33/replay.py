"""Exact protected samples, historical implementations kept read-only."""
from .fit import score,Q
from .common import *

def original_score(a,y):
    a=np.sort(np.expm1(a));yy=np.expm1(y);p=(np.sum(a>0)+.5)/(len(a)+1)
    return dict(p_up=p,brier=(p-(yy>0))**2,correct=int((p>=.5)==(yy>0)),crps=np.abs(a-yy).mean()-a@(2*np.arange(len(a))-len(a)+1)/len(a)**2,actual=yy)

def main():
    y=read(prior(16)/'session-targets.csv',index_col=0).fillna({'cohort':''});f=read(prior(16)/'decision-features.csv.gz');x=f[f.cutoff.eq('08:55')].set_index('day').reindex(y.index);g=x.gift_proxy.to_numpy();yy=y.gap.to_numpy();rows=[];d=y.index.to_numpy()
    old=read(prior(16)/'opening-0855-scores.csv.gz');old=old[old.model.eq('gift_raw')].set_index('day');errors=[];laws=[]
    for day,r in old.iterrows():
      i=int(np.flatnonzero(d==day)[0]);ii=np.flatnonzero((np.arange(len(d))<i)&(y.label_gap.to_numpy()<day)&np.isfinite(g)&np.isfinite(yy))[-160:];res=yy[ii]-g[ii];a=g[i]+np.quantile(res-np.median(res),Q);sc=original_score(a,yy[i]);errors.append(max(abs(sc[k]-r[k]) for k in ['p_up','brier','crps']));laws.append(a);rows.append(dict(day=day,n_train=len(ii),clock='08:55',model='exact_V16_GIFT',**sc))
    write('replay/V16-opening.csv',pd.DataFrame(rows));np.savez_compressed(target('replay/V16-opening-laws.npz'),atoms=np.stack(laws));assert len(rows)==248 and max(errors)<1e-12
    v17=read(prior(17)/'opening-forecasts.csv.gz');v17=v17[v17.cutoff.eq('08:55')&v17.model.eq('raw_overnight')]
    write('replay/V17-opening.csv',v17)
    save('replay/opening.json',dict(target='O/Cprev-1',clock='08:55',V16=dict(n=len(rows),brier=np.mean([r['brier'] for r in rows]),accuracy=np.mean([r['correct'] for r in rows]),crps=np.mean([r['crps'] for r in rows]),max_error=max(errors)),V17=dict(n=len(v17),brier=v17.brier.mean(),accuracy=v17.correct.mean()),note='V16 and V17 independently guarded vendor/anchor constructions are distinct recipes; do not replace0.100841 with0.100795. Exact V16 double-precision quantile recipe, not float32law rounding, used above.'))
    # One-step V27 state QLIKE: annualized tqv=252*(gap²+RV5subsampled+closing-reconciliation²), not square of daily return.
    a=read(prior(27)/'forensics/origin-states.csv');b=read(prior(27)/'paths/origin-states.csv');a=a.merge(b[['day','RE_vol','HAR_vol','GIFT_vol']],on='day');hf=read(prior(27)/'database/daily-realized-measures.csv',index_col=0);r=[]
    for col in ['G_state_vol','S_state_vol','RE_vol','HAR_vol','GIFT_vol']:
      for proxy in ['next_tqv_vol','next_daily_abs']:
        actual=a[proxy].to_numpy()**2*(252 if proxy=='next_daily_abs' else 1);pred=a[col].to_numpy()**2;q=np.maximum(actual,1e-10)/pred
        r.append(dict(state=col,proxy=proxy,n=len(a),qlike=np.mean(q-np.log(q)-1),clock='native09:10 with08:55GIFT',target='origin session full tqv variance' if proxy=='next_tqv_vol' else 'origin session squared closeclose return'))
    write('replay/V27-risk.csv',pd.DataFrame(r));write('replay/V27-origin-states.csv',a);ref=read(prior(27)/'validation/state-accuracy.csv');z=pd.DataFrame(r).merge(ref,on=['state','proxy'],suffixes=('','_old'));assert (z.qlike-z.qlike_old).abs().max()<1e-12
    save('replay/V27-risk.json',dict(max_qlike_error=(z.qlike-z.qlike_old).abs().max(),maturity='Origin i observes completed i-1cash; target session i, termed nextsession from previousclose. Not wholly future i+1 after today.',same_session_tqv_error=float(np.max(np.abs(a.next_tqv_vol.to_numpy()**2-252*hf.loc[a.day,'tqv_5m'].to_numpy()))),original_proxy_floor=1e-10))
    from research.nifty_forecast_v29.data import parents,native
    from research.nifty_forecast_v24.laws import score as oldscore
    checks=[]
    for h in [5,21]:
      for clock in ['previous_1700','preauction_0855','native_0910']:
        e,ll=native(h) if clock=='native_0910' else parents(h,clock);err=[]
        for row,law in zip(e.itertuples(),ll):
          ss=oldscore(law,row.actual,h);err.append(abs(ss['crps']-row.crps))
        checks.append(dict(horizon=h,clock=clock,n=len(e),brier=e.brier.mean(),crps=e.crps.mean(),max_error=max(err)))
    write('replay/weekly-monthly-protected.csv',pd.DataFrame(checks));assert max(z['max_error'] for z in checks)<1e-12
    # Legacy V1/V2 share the original tree rather than numbered directories.
    inv=[];excerpts=[]
    for p in (ROOT/'artifacts/nifty_forecast').rglob('*'):
      if not p.is_file() or 'forward_runtime' in p.parts:continue
      inv.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
      if p.suffix=='.md':
        t=p.read_text(encoding='utf-8',errors='replace');excerpts.append(dict(path=p.relative_to(ROOT).as_posix(),title=t.splitlines()[0] if t else '',excerpt=t[:4000],chars=len(t)))
    write('audit/legacy-V1-V2-before.csv',pd.DataFrame(inv));write('audit/legacy-V1-V2-narratives.csv.gz',pd.DataFrame(excerpts));print('Exact protected replays completed',flush=True)
if __name__=='__main__':main()
