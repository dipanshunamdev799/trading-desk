"""Raw versus common-market-conditioned India/sector transmission, auxiliary only."""
import numpy as np,pandas as pd
from .study_20261130 import *
from .database_20261130 import BASE,GROUPS
from .endpoint_20261130 import parent_data
from .mechanisms_20261130 import ridge


def main():
    if (OUT/'mechanisms/raw-and-sector-cases.csv.gz').exists():raise RuntimeError('Preserve completed auxiliary run')
    F=pd.read_csv(OUT/'database/features.csv',index_col=0);m=pd.read_csv(V25/'database/daily-observations.csv',index_col=0)
    raw=pd.read_csv(RAW/'database/cross-asset-daily.csv');raw=raw[raw.window.eq('frozen')]
    sector=raw[raw.series.str.startswith('nse_nifty_')].pivot_table(index='local_day',columns='series',values='close',aggfunc='last').reindex(m.index)
    specs=[('oil_currency','oil_fx_add','oil_fx_product','nse_nifty_energy'),('rates_finance','rates_add','rate_innov','nse_nifty_fin_service'),
           ('risk_appetite','risk_add','risk_disagreement','nse_nifty_infra'),('industrial','growth_add','industrial_innov','nse_nifty_metal')]
    rows=[]
    for h in (5,21):
        e,_=parent_data(h)
        for mechanism,group,feature,sec in specs:
            y_index=np.full(len(m),np.nan);y_sector=y_index.copy()
            for j in range(1,len(m)-h+1):
                y_index[j]=float(m.daily_log.iloc[j:j+h].sum())
                y_sector[j]=float(np.log(sector[sec].iloc[j+h-1]/sector[sec].iloc[j-1])-y_index[j])
            for c in e.itertuples():
                i=m.index.get_loc(c.day);tr=np.arange(max(42,i-h-251),i-h+1)
                for target_name,y in [('NIFTY_log_return',y_index),('sector_relative_log_return',y_sector)]:
                    tt=tr[np.isfinite(y[tr])]
                    for design,cols in [('own_common',BASE),('raw_economic',[feature]),('conditional_economic',BASE+GROUPS[group]+[feature])]:
                        X=F[cols].to_numpy();pred,_,_=ridge(X[tt],y[tt],X[i])
                        rows.append(dict(day=c.day,horizon=h,cohort=c.cohort,mechanism=mechanism,sector=sec,target=target_name,design=design,prediction=pred,actual=y[i],squared_error=(pred-y[i])**2,n_train=len(tt)))
    t=pd.DataFrame(rows);write('mechanisms/raw-and-sector-cases.csv.gz',t)
    write('comparison/raw-and-sector-transmission.csv',t.groupby(['horizon','mechanism','sector','target','design']).agg(n=('day','size'),mse=('squared_error','mean')).reset_index())
    save('mechanisms/auxiliary-definition.json',dict(primary_selection_unchanged=True,scope='Raw versus common-market conditional transmission and next5/21sector-relative returns, using the four predeclared economic mechanisms; not eligible for promotion or endpoint-family reselection.',sector_return='Actual sector log close-to-close return over original h sessions minus actual NIFTY log return, including completed overnight moves.',time_gate='Only previous fully matured labels used to fit; actual sector outcomes are future labels, never current covariates.'))
    print('Raw and sector transmission cases',len(t),flush=True)


if __name__=='__main__':main()
