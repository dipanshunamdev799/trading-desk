"""DesignB: exact future-session counts, distinct marginal endpoint targets."""
from .common import *
from .data import daily,features,parents
from .fit import *
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import score
from scipy.special import ndtri
import gzip

def main():
    if (OUT/'remaining/cases.csv.gz').exists():raise RuntimeError('Preserve DesignB')
    m=daily();r=m.daily_log.to_numpy();n=len(m);pops={h:parents(h)[0].set_index('day') for h in [5,21]};rows=[];states=[];grid=ndtri((np.arange(257)+.5)/257)
    for clock in ['preauction_0855',*LATE]:
        f=features(clock).reindex(m.index);valid=f.available.fillna(False).to_numpy(bool);X=f[['prior_daily_return','prior5','trailing_sigma']].to_numpy()
        # Current observed price enters only the genuinely intraday endpoint model.
        if clock in LATE:X=np.c_[X,f.known_move/f.trailing_sigma,f.log_rv_ratio]
        remaining=np.log(m.close.to_numpy()/f.mark.to_numpy())
        for h in HORIZONS:
            future=np.array([r[i+1:i+h+1].sum() if i+h<n else np.nan for i in range(n)])
            pop=pops[21 if h==21 else 5]
            for kind,y in [('h_full_future_sessions',future),('remaining_today_plus_h_full_sessions',future+remaining)]:
                for i in range(100,n-h):
                    day=m.index[i]
                    if day not in pop.index or not valid[i] or not np.isfinite(y[i]):continue
                    # Last label j+h at18:00 before current day => j <= i-h-1.
                    tr=np.arange(max(42,i-h-252),i-h);tr=tr[valid[tr]&np.isfinite(y[tr])]
                    if len(tr)<40:continue
                    A,q,tf=transform(X[tr],X[i]);b=linear(A,y[tr]);mu=float(q@b);sd=max(float(np.std(y[tr]-A@b)),1e-5)
                    law=Law.build(np.expm1(mu+sd*grid));sr=score(law,float(np.expm1(y[i])),h)
                    states.append(dict(day=day,horizon=h,clock=clock,kind=kind,training_days=m.index[tr].tolist(),last_training_target=m.index[tr[-1]+h],parameters=b,transform=tf,mu=mu,sigma=sd))
                    rows.append(dict(day=day,horizon=h,clock=clock,kind=kind,cohort=pop.loc[day,'cohort'],target=m.index[i+h],reference=float(m.close.iloc[i]) if kind=='h_full_future_sessions' else float(f.mark.iloc[i]),reference_known_at_clock=kind!='h_full_future_sessions',n_train=len(tr),state=len(states)-1,mu_log=mu,sd_log=sd,**sr))
            print('Fixed fullfuture horizon',clock,h,flush=True)
    write('remaining/cases.csv.gz',pd.DataFrame(rows))
    with gzip.open(target('remaining/fitted-states.json.gz'),'wt',encoding='utf-8') as z:json.dump(clean(states),z,allow_nan=False,separators=(',',':'))
    save('remaining/definition.json',dict(horizons=HORIZONS,full='Close(current-session)→close(sessioni+h); future referenceclose is notknownyet and markedunknown. Forecast return randomvariable can still be forecastbefore reference isrealized.',mark='Current bufferedmark→close(sessioni+h), includes unknownrestofcurrentdayplushexactfullfuture sessions.',clockA='Previous17:00 exactoriginal5/21replayonly; notfabricated fornew1/2/3/10/15horizonlaws.',joint='These separately fitted Gaussianmarginals are not a commonjointpathlaw; no claimofhorizoncoherence forB. H08 coherentcommon pathsapplyAonly.',threshold='No selectionorhyperparametersweep; auxiliarychronologicalpricecontrolreplay'))

if __name__=='__main__':main()
