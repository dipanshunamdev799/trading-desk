"""Additional prequential state bins; no new forecasting model or hypothesis."""
from .common import *
from .data import daily,parents,features
from .fit import mature_sets

def main():
    m=daily();positions=dict(zip(m.index,range(len(m))));ep=read_csv(OUT/'endpoints/cases.csv.gz');rev=read_csv(OUT/'revisions/cases.csv.gz');fam=read_csv(OUT/'disagreement/family-probabilities.csv');risk=read_csv(OUT/'risk/cases.csv.gz');rows=[];dis=[];conditioning=[]
    # Diagnostic naming repair: departure fromneutral anddeparturefromhistoricalfrequency differ.
    bins=read_csv(OUT/'reliability/conditional-casebook.csv.gz');original=target('reliability/conditional-casebook-before-baseline-label-audit.csv.gz')
    if not original.exists():original.write_bytes((OUT/'reliability/conditional-casebook.csv.gz').read_bytes())
    bins.loc[bins.variable.eq('departure_historical'),'variable']='departure_neutral'
    additions=[]
    for h in [5,21]:
        e,_=parents(h);ff=fam[fam.horizon.eq(h)].set_index('day').reindex(e.day);p0=ep[ep.horizon.eq(h)&ep.clock.eq('preauction_0855')&ep.model.eq('no_update')].set_index('day').reindex(e.day)
        y=e.actual.gt(0).to_numpy(float);future_rv=risk[risk.horizon.eq(h)&risk.clock.eq('preauction_0855')&risk.model.eq('Gaussian_no_update')].set_index('day').reindex(e.day).rv_actual.to_numpy()
        for clock in ['preauction_0855',*LATE]:
            f=features(clock).reindex(e.day);t=ep[ep.horizon.eq(h)&ep.clock.eq(clock)&ep.model.eq('no_update' if clock=='preauction_0855' else 'clock_update')].set_index('day').reindex(e.day);valid=t.p.notna().to_numpy();sets=mature_sets(e,f.decision_ns.to_numpy(np.int64));sets=[tr[valid[tr]] for tr in sets]
            departure=np.full(len(e),np.nan)
            for i,tr in enumerate(sets):
                if len(tr)>=40 and valid[i]:departure[i]=abs(t.p.iloc[i]-(y[tr].sum()+10)/(len(tr)+20))
            for i,tr in enumerate(sets):
                if not valid[i] or len(tr)<40:continue
                history=tr[np.isfinite(departure[tr])]
                if len(history)>=40:
                    cut=np.quantile(departure[history],[.25,.5,.75]);b=int(np.searchsorted(cut,departure[i],side='left'));additions.append(dict(day=e.day.iloc[i],horizon=h,cohort=e.cohort.iloc[i],clock=clock,variable='departure_historical',bin=b,value=departure[i],lower=cut[b-1] if b>0 else np.nan,upper=cut[b] if b<3 else np.nan,p=t.p.iloc[i],actual_up=int(y[i]),brier=t.brier.iloc[i],crps=t.crps.iloc[i],log_loss=t.log_loss.iloc[i],cover80=t.cover80.iloc[i],n_train=len(history)))
                for var,vals in [('family_disagreement',ff.disagreement.to_numpy()),('absolute_trend',abs(f.trend_z.to_numpy())),('opening_risk',f.log_rv_ratio.to_numpy())]:
                    tt=tr[np.isfinite(vals[tr])]
                    if len(tt)<40 or not np.isfinite(vals[i]):continue
                    cuts=np.quantile(vals[tt],[1/3,2/3]);state=int(np.searchsorted(cuts,vals[i],side='left'));dis.append(dict(day=e.day.iloc[i],horizon=h,clock=clock,cohort=e.cohort.iloc[i],variable=var,bin=state,value=vals[i],p=t.p.iloc[i],uncertainty=t.p.iloc[i]*(1-t.p.iloc[i]),width=t.width80.iloc[i],future_rv=future_rv[i],future_abs_return=abs(e.actual.iloc[i]),brier=t.brier.iloc[i],crps=t.crps.iloc[i],cover80=t.cover80.iloc[i],n_train=len(tt)))
        # Adjacent revision persistence and agreement; all bins are determined before outcomes.
        prior=np.zeros(len(e))
        for clock in LATE:
            z=rev[rev.horizon.eq(h)&rev.clock.eq(clock)].set_index('day').reindex(e.day);f=features(clock).reindex(e.day);valid=z.delta_p.notna().to_numpy();sets=mature_sets(e,f.decision_ns.to_numpy(np.int64))
            for i,tr in enumerate(sets):
                tr=tr[valid[tr]]
                if not valid[i] or len(tr)<40:continue
                trendcut=np.nanquantile(abs(f.trend_z.to_numpy()[tr]),[.2,.8]);rvcut=np.nanquantile(f.log_rv_ratio.to_numpy()[tr],[.2,.8]);trend=abs(f.trend_z.iloc[i]);rv=f.log_rv_ratio.iloc[i]
                agreement=float(np.mean(np.sign(ff[[f'p_{j}' for j in range(4)]].iloc[i].to_numpy()-.5)==np.sign(z.delta_p.iloc[i])))
                rows.append(dict(day=e.day.iloc[i],horizon=h,clock=clock,cohort=e.cohort.iloc[i],persistent_sign=int(np.sign(prior[i])==np.sign(z.delta_p.iloc[i])) if prior[i]!=0 else -1,family_agreement=agreement,trend_state='strong' if trend>trendcut[1] else ('weak' if trend<trendcut[0] else 'middle'),opening_risk_state='high' if rv>rvcut[1] else ('low' if rv<rvcut[0] else 'middle'),brier_gain=z.brier_gain.iloc[i],crps_gain=z.crps_gain.iloc[i],delta_p=z.delta_p.iloc[i],reward=z.reward.iloc[i],penalty=z.revision_penalty.iloc[i],n_train=len(tr)))
            prior=np.nan_to_num(z.delta_p.to_numpy())
    bins=pd.concat([bins,pd.DataFrame(additions)],ignore_index=True);write('reliability/conditional-casebook.csv.gz',bins)
    write('comparison/conditional-reliability.csv',bins.groupby(['horizon','clock','variable','bin']).agg(n=('day','size'),p=('p','mean'),frequency=('actual_up','mean'),brier=('brier','mean'),crps=('crps','mean'),log_loss=('log_loss','mean'),cover80=('cover80','mean')).reset_index())
    d=pd.DataFrame(dis);write('disagreement/conditional-casebook.csv.gz',d);write('comparison/disagreement-future-risk.csv',d.groupby(['horizon','clock','variable','bin']).agg(n=('day','size'),mean_disagreement_or_state=('value','mean'),mean_uncertainty=('uncertainty','mean'),width=('width','mean'),future_rv=('future_rv','mean'),future_abs_return=('future_abs_return','mean'),brier=('brier','mean'),crps=('crps','mean'),cover80=('cover80','mean')).reset_index())
    z=pd.DataFrame(rows);write('revisions/state-casebook.csv',z)
    for variable in ['persistent_sign','family_agreement','trend_state','opening_risk_state']:
        write('comparison/revision-by-'+variable+'.csv',z.groupby(['horizon','clock',variable]).agg(n=('day','size'),brier_gain=('brier_gain','mean'),crps_gain=('crps_gain','mean'),mean_revision=('delta_p','mean'),reward=('reward','mean'),revision_penalty=('penalty','mean')).reset_index())
    save('verification/diagnostic-definition-audit.json',dict(new_primary_hypotheses=0,new_fitted_forecast_models=0,departure_neutral='abs(p-.5), oldduplicate confidence diagnostic now correctlynamed',departure_historical='abs(p-(pastmaturedpositives+10)/(n+20)); ownhistoricalquantilebins require40pastavailabledeviations',disagreement='Chronologicaltertilesoffamilyspread,trendstrengthandprefixrisk; futureRV/absreturnareoutcomesonly',revision='Persistenceofadjacentsignedprobabilitychanges; fourfamiIyagreement; training20/80trend/riskstates',meaning='Descriptiveconditionaldiagnostics,notnewselecteddiscoveries. Existingmodelcoefficients/probabilitiesunchanged.'))
    print('Conditional disagreement/revision and historical-baseline diagnostic audit complete',flush=True)

if __name__=='__main__':main()
