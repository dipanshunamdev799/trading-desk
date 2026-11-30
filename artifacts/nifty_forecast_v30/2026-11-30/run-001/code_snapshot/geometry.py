"""Unambiguous close-path drawdowns and paired scenario convergence controls."""
from .common import *
from .models import *
from .evaluate import scalar

def close_dd(path):
    prices=np.exp(np.c_[np.zeros(len(path)),path[:,:,3]]);return np.max(1-prices/np.maximum.accumulate(prices,axis=1),axis=1)
def main():
    m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');p=read_csv(OUT/'models/parameters.csv',float_precision='round_trip').set_index(['day','parent','clock']);rows=[];conv=[]
    for day in sorted(pop.day.unique()):
        i=m.index.get_loc(day);z=np.load(OUT/'parents'/f'{day}.npz')
        for parent in PARENTS:
            base=future(z[parent])
            for clock in PRIMARY_CLOCKS:
                q=p.loc[day,parent,clock]
                if not q.available:continue
                for arm in ['parent','future_scale','asymmetry','conditional_shape']:
                    path,w,_=build(base,arm,q.delta,q.tilt,q.ivdelta,q.asym,q.rho)
                    for h in [5,21]:
                        if i+h>=len(m) or not ((pop.day==day)&(pop.horizon==h)).any():continue
                        actual=np.log(m.close.iloc[i+1:i+h+1].to_numpy()/m.close.iloc[i])[None,:,None];actual=np.repeat(actual,4,axis=2);sc=scalar(close_dd(path[:,:h]),float(close_dd(actual)[0]),w);rows.append(dict(day=day,parent=parent,clock=clock,horizon=h,model=arm,**sc))
        extra=OUT/'convergence'/f'{day}.npz'
        if extra.exists():
            zz=np.load(extra)
            for parent in PARENTS:
                for clock in PRIMARY_CLOCKS:
                    q=p.loc[day,parent,clock]
                    if not q.available:continue
                    for n in [512,1024,2048]:
                        base=future(zz[parent][:n])
                        for arm in ['parent','future_scale','asymmetry','conditional_shape']:
                            path,w,_=build(base,arm,q.delta,q.tilt,q.ivdelta,q.asym,q.rho);rr=increments(path)[:,:,3]
                            for h in [5,21]:
                                if i+h>=len(m):continue
                                actual=float(np.sqrt(252*np.mean(m.daily_log.iloc[i+1:i+h+1].to_numpy()**2)));sc=scalar(np.sqrt(252*np.mean(rr[:,:h]**2,axis=1)),actual,w);conv.append(dict(day=day,parent=parent,clock=clock,draws=n,model=arm,horizon=h,rv_crps=sc['crps']))
    write('scores/close-drawdown.csv.gz',pd.DataFrame(rows));write('verification/paired-candidate-convergence.csv',pd.DataFrame(conv))
    save('verification/metric-definitions.json',dict(RV='sqrt(252/h*sum daily logreturn²); C excludescurrent; B firstreturn=mark→close, normalizesbyoriginalh, notfullsessionduration.',down_up='Dailyclose-to-close semivariances:252/h*sum(min(r,0)²) andpositivecounterpart; notHFsemivariances.',range='Savedmainrange=exp(maxloghigh-minloglow)-1, high/lowratio. Differentfrompreviousclose-normalizedhighminuslow; cross-versionrangelevelsnotdirectlycompared.',drawdown='Main drawdown isOHLCupperenvelope: eachsessionhighmayprecedelow. Intrabarorderingunknown; notclaimedtrueintradaymaximum. Supplementaryclose_drawdownisexactonclosegridandlowerboundontrueintradayDD.',barriers='Touchat1.5%forh5and4%forh21; endpointtailsuse2%/5%. Bsurvivalbarriersusegenuineminutesuffixhighlowanddropalreadyresolvedevents.',convergence='512/1024/2048nestedcommonpanels, parent/H1/H5/H6 onpredeclared dates; fixedfittedheads, notextraindependentmarketepisodes.',source_vintage='Retrospective frozenreconstruction.18:15availabilityusesconservative18:00completionassumption, notproofofoldvendorreceipt. No freshintradayIV/BidAsk/depth data invented.'))
    print('Close-grid drawdownandpairedcandidateconvergenceauditcomplete',flush=True)

if __name__=='__main__':main()
