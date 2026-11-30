"""Authentic unknown-suffix barriers and additive HF-QV accounting."""
from .common import *
from .models import future,scaled

def main():
    m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');F=read_csv(OUT/'database/clock-snapshots.csv.gz');params=read_csv(OUT/'models/parameters.csv',float_precision='round_trip').set_index(['day','parent','clock']);z=np.load(V26/'database/intraday-minute-quotes.npz');daily={};rows=[];barriers=[]
    for day in m.index:
        ids=np.flatnonzero((z['days']==day)&z['eligible']&~z['conflicting']);ids=ids[np.argsort(z['start_utc_ns'][ids])];p=z['ohlc'][ids]
        if not len(p):continue
        prev=m.previous_close.loc[day];rv=np.diff(np.log(np.r_[p[0,0],p[:,3]]));total=float(np.log(p[0,0]/prev)**2+rv@rv+np.log(m.close.loc[day]/p[-1,3])**2) if prev>0 else np.nan;daily[day]=dict(ids=ids,prices=p,total=total)
    for day in sorted(pop.day.unique()):
        i=m.index.get_loc(day);d=daily[day];ids=d['ids'];p=d['prices']
        for clock in ['1500','1815']:
            f=F[F.day.eq(day)&F.clock.eq(clock)].iloc[0]
            if not f.available:continue
            cap=int(f.decision_ns)-60_000_000_000 if clock=='1500' else stamp(day,'18:00');known=z['close_utc_ns'][ids]<=cap;unknown=~known;mark=f.mark
            prefix=p[known];r=np.diff(np.log(np.r_[p[0,0],prefix[:,3]]));observed=float(np.log(p[0,0]/f.previous_close)**2+r@r)
            if clock=='1815':observed=d['total'];remaining=0.;suffixhi=suffixlo=mark
            else:
                tail=p[unknown];rr=np.diff(np.log(np.r_[mark,tail[:,3],m.close.loc[day]]));remaining=float(rr@rr);suffixhi=float(max(mark,tail[:,1].max(),m.close.loc[day]));suffixlo=float(min(mark,tail[:,2].min(),m.close.loc[day]))
            assert abs(d['total']-observed-remaining)<1e-12
            for h in [5,21]:
                if not ((pop.day==day)&(pop.horizon==h)).any():continue
                later=sum(daily[m.index[k]]['total'] for k in range(i+1,i+h));cum=d['total']+later
                cross=float(m.daily_log.iloc[i]**2-(f.known_move**2+np.log(m.close.loc[day]/mark)**2));identity=float(2*f.known_move*np.log(m.close.loc[day]/mark));assert abs(cross-identity)<1e-12
                rows.append(dict(day=day,clock=clock,horizon=h,observed_QV=observed,remaining_QV=remaining+later,total_QV=cum,additivity_error=abs(cum-observed-remaining-later),daily_CC_square_cross_term=cross,cross_term_identity_error=abs(cross-identity),fraction_observed=observed/cum if cum>0 else np.nan))
                for parent in ['Gaussian_EGARCH','raw_IV']:
                    raw=np.load(OUT/'parents'/f'{day}.npz')[parent];base=future(raw);q=params.loc[(day,parent,clock)];remfrac=31/375 if clock=='1500' else 0.;first=raw[:,0,:].astype(float)*np.sqrt(remfrac)
                    for arm,fc in [('parent',base),('future_scale',scaled(base,q.delta))]:
                        path=np.concatenate([first[:,None,:],fc+first[:,3,None,None]],axis=1)[:,:h];hi=np.maximum(path[:,:,1].max(axis=1),0)+f.known_move;lo=np.minimum(path[:,:,2].min(axis=1),0)+f.known_move
                        actualhi=max(np.log(suffixhi/f.previous_close),np.log(m.high.iloc[i+1:i+h].max()/f.previous_close));actuallo=min(np.log(suffixlo/f.previous_close),np.log(m.low.iloc[i+1:i+h].min()/f.previous_close))
                        for side,threshold,forecast,actual,already in [('up',np.log1p(.015 if h==5 else .04),hi,actualhi,np.log(f.prefix_high/f.previous_close)>=np.log1p(.015 if h==5 else .04)),('down',np.log1p(-(.015 if h==5 else .04)),lo,actuallo,np.log(f.prefix_low/f.previous_close)<=np.log1p(-(.015 if h==5 else .04)))]:
                            event=actual>=threshold if side=='up' else actual<=threshold;pro=float(np.mean(forecast>=threshold if side=='up' else forecast<=threshold));barriers.append(dict(day=day,horizon=h,clock=clock,parent=parent,model=arm,side=side,already_resolved=bool(already),survival_eligible=not already,p=pro,actual=int(event),brier=(pro-event)**2,fixed_window_p=1. if already else pro))
    write('decomposition/additive-HF-and-CC-identity.csv',pd.DataFrame(rows));write('decomposition/survival-barriers.csv',pd.DataFrame(barriers))
    save('decomposition/target-definitions.json',dict(A='Originalclose-to-closeRV; daily(totalreturn)² includes2*prefix*suffix cross-term. KnownminuteQVcannotbe subtractedfromit.',B='Remainingmark→close return² + subsequentCCreturn², originalhdenominator; sourcecutoff14:59at15:00includesonewithheldlatencyminute. Cstrictfutureexcludescurrentday.',HF='Additivegap²+minutecloseincrements²+officialclose reconciliation²; measureddecompositiononly, noOHLC-onlyQVforecastclaimed.',barriers='Unknownsuffixusesgenuineminutehighlow; survivalconditiononlywhereprefixhasnottouchedoriginalbarrier; alreadyresolvedeventsnotcreditedasfutureprediction',variance_observation='ObservedminuteQVdirectlyresolvespartofHFtarget; itisnotanobservedCTCvariancecomponent.'))
    print('Unknownsuffixbarriers and exactvarianceidentities saved',flush=True)

if __name__=='__main__':main()
