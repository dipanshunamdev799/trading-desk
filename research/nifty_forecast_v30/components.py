"""Future overnight/regular variance identities; no additional fitted head."""
from .common import *
from .models import *

def main():
    m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');f=read_csv(OUT/'database/clock-snapshots.csv.gz');p=read_csv(OUT/'models/parameters.csv',float_precision='round_trip').set_index(['day','parent','clock']);rows=[];worst=0.
    for day in sorted(pop.day.unique()):
        i=m.index.get_loc(day);bank=np.load(OUT/'parents'/f'{day}.npz')
        for parent in PARENTS:
            base=future(bank[parent])
            for clock in PRIMARY_CLOCKS:
                q=p.loc[day,parent,clock];snap=f[f.day.eq(day)&f.clock.eq(clock)].iloc[0]
                if not q.available:continue
                source='overnight_dominated' if abs(snap.gap_z)>abs(snap.trend_z) else 'regular_session_dominated'
                for arm in ['parent','future_scale','past_decay','asymmetry']:
                    path,w,_=build(base,arm,q.delta,q.tilt,q.ivdelta,q.asym,q.rho);legs=increments(path);gap=legs[:,:,0];regular=legs[:,:,3]-legs[:,:,0]
                    for h in [5,21]:
                        co=pop[pop.day.eq(day)&pop.horizon.eq(h)]
                        if not len(co) or i+h>=len(m):continue
                        g=float(252*w@np.mean(gap[:,:h]**2,axis=1));r=float(252*w@np.mean(regular[:,:h]**2,axis=1));cross=float(504*w@np.mean(gap[:,:h]*regular[:,:h],axis=1));total=float(252*w@np.mean(legs[:,:h,3]**2,axis=1));err=abs(total-g-r-cross);worst=max(worst,err)
                        ag=m.overnight_log.iloc[i+1:i+h+1].to_numpy();ar=m.regular_log.iloc[i+1:i+h+1].to_numpy();rows.append(dict(day=day,horizon=h,parent=parent,clock=clock,model=arm,cohort=co.cohort.iloc[0],current_shock_origin=source,forecast_overnight_variance=g,forecast_regular_variance=r,forecast_cross_term=cross,forecast_total_variance=total,actual_overnight_variance=252*np.mean(ag**2),actual_regular_variance=252*np.mean(ar**2),actual_cross_term=504*np.mean(ag*ar),identity_error=err))
    assert worst<1e-12;d=pd.DataFrame(rows);write('scores/overnight-regular-components.csv.gz',d);write('comparison/overnight-regular-components.csv',d.groupby(['horizon','parent','clock','model','current_shock_origin']).agg(n=('day','size'),forecast_overnight_variance=('forecast_overnight_variance','mean'),forecast_regular_variance=('forecast_regular_variance','mean'),forecast_cross_term=('forecast_cross_term','mean'),actual_overnight_variance=('actual_overnight_variance','mean'),actual_regular_variance=('actual_regular_variance','mean'),actual_cross_term=('actual_cross_term','mean')).reset_index());save('verification/component-definition.json',dict(max_covariance_identity_error=worst,identity='E(CCreturn²)=E(gap²)+E(regular²)+2E(gap*regular); neverassumecross-termzero',scope='Diagnosticofexistingjointlaws; notseparatelyfittedovernightandintradayvolatilitymodels',current_shock_source='Compareabsknowngap_zandknowntrend_zbeforeforecast; nofullsamplethresholdorunknowncloseat15:00'))
    print('Futureovernight/regularcomponentidentityauditcomplete',flush=True)

if __name__=='__main__':main()
