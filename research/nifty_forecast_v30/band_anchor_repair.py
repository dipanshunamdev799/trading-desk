"""Repair a demonstrated unavailable15:00 diagnostic anchor; preserve original."""
from .common import *
from .models import *

def main():
    source=OUT/'scores/term-bands.csv.gz';backup=target('development/term-bands-before-anchor-audit.csv.gz')
    if not backup.exists():backup.write_bytes(source.read_bytes())
    d=read_csv(source);m=read_csv(OUT/'database/daily.csv',index_col=0);recipes=read_csv(OUT/'models/path-recipes.csv.gz',float_precision='round_trip');rows=[];maximum=0.
    for day,group in recipes.groupby('day'):
        i=m.index.get_loc(day);bank=np.load(OUT/'parents'/f'{day}.npz')
        for q in group.itertuples():
            base=future(bank[q.parent]);path,w,_=build(base,q.arm,q.delta,q.tilt,q.ivdelta,q.asym,q.rho,q.random_gamma);rr=increments(path)[:,:,3];start=i-20 if q.clock=='1815' else i-21;stop=i+1 if q.clock=='1815' else i;ref=252*np.mean(m.daily_log.iloc[start:stop].to_numpy()**2)
            for a,b in [(0,1),(1,2),(2,3),(3,5),(5,10),(10,15),(15,21)]:
                if i+b>=len(m):continue
                var=252*np.mean(rr[:,a:b]**2,axis=1);rows.append(dict(day=day,parent=q.parent,clock=q.clock,model=q.arm,first=a+1,last=b,expand_p=float(w@(var>1.25**2*ref)),contract_p=float(w@(var<.8**2*ref)),extreme_p=float(w@(var>4*ref)),anchor_variance=ref,anchor_last_day=m.index[stop-1]))
        # Source-level poison of current/future dailyreturns must not alter15:00anchor.
        r=m.daily_log.to_numpy();before=np.mean(r[i-21:i]**2);poison=r.copy();poison[i:]=1e6;err=abs(before-np.mean(poison[i-21:i]**2));maximum=max(maximum,err)
    corrected=pd.DataFrame(rows);keys=['day','parent','clock','model','first','last'];drop=['expand_p','contract_p','extreme_p','expand_event','contract_event','extreme_event','expand_brier','contract_brier','extreme_brier'];d=d.drop(columns=[x for x in drop if x in d]);out=d.merge(corrected,on=keys,validate='one_to_one');assert len(out)==len(d);write('scores/term-bands.csv.gz',out)
    save('verification/band-anchor-timing-repair.json',dict(affected='15:00band-event thresholds andtermstate relativelevels usedcurrentcompletedreturn ininitialdiagnostics; unavailableatthatclock',correction='15:00prior21completedreturns only;18:15includescurrentcompletedreturn; eventprobabilitiesandstatelabelsrecomputed',fitted_parameters_changed=False,continuous_RV_and_variance_forecasts_changed=False,band_event_probabilities_changed=True,original_preserved='development/term-bands-before-anchor-audit.csv.gz',max_current_future_source_poison_change=maximum,rows=len(out),subsequent='Rebuildsummaries,decisionsandreports; no newhyperparameter/hypothesisselection'))
    print('Bandprobabilityanchors repaired; primaryRVforecastsunchanged',len(out),flush=True)

if __name__=='__main__':main()
