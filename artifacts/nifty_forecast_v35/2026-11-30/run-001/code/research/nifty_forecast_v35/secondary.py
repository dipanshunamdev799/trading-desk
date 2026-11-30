"""Predetermined secondary HAR extensions and movement-focused source ablations."""
from .engine import *
from research.nifty_forecast_v34.fit import donor_quantiles

def run(development=False):
    d=load();dates=d.i.to_numpy();keys=cells(d);d['time_square']=d.time_fraction**2;d['time_sine']=np.sin(np.pi*d.time_fraction);d['known_overnight_sq']=d.gap**2;d['negative_variation_share']=d.prefix_negative_rate/(d.prefix_positive_rate+d.prefix_negative_rate).clip(lower=1e-12);har={
      'seasonality':['time_square','time_sine'], 'overnight':['known_overnight_sq','lag_overnight_sq','lag_rv_5m_ss'], 'semivariance':['prefix_positive_rate','prefix_negative_rate','negative_variation_share','lag_rs_pos_5m','lag_rs_neg_5m'], 'jump_proxy':['prefix_jump_proxy','lag_jump_5m'], 'realized_range':['donchian_width','bb_width','opening_range_ratio','prior_range','lag_parkinson'], 'IV':['iv_skew','iv_term','live_dte'], 'context':CONTEXT}
    sources={'remove_context':COMP,'remove_compression':CONTEXT,'technical':COMP+TECH,'domestic':COMP+GROUPS['domestic'],'global':COMP+GROUPS['global'],'GIFT':COMP+['expected_gap','gift_cash_basis','opening_surprise','surprise_z'],**{k:COMP+v for k,v in GROUPS.items() if k.startswith('memory_')},'internals':COMP+['basket_above','basket_dispersion','basket_last5','basket_concentration']};eventparents=event_parents(d);Y=d[['expansion','contraction','magnitude50']].to_numpy();QV=d.rv.to_numpy();PH=d.log_har.to_numpy();rvpred={name:np.full(len(d),np.nan) for name in har};eventpred={name:np.full((len(d),3),np.nan) for name in sources};out=[];states=[];stage='development' if development else 'actual'
    save('secondary/specifications.json',dict(utc=now(),primary=False,HAR_extensions=har,movement_source_groups=sources,methods='Same dateweighted nested25/125ridge; prequential protectedHAR expectedlogQV offset, empiricalsamecell residual160quantiles; all static features past-known. Jump columns are statistical proxies, not confirmed jumps.',selection='Nominate one HAR extension using2025date-averageQLIKE only, before2026secondary fits; no secondary qualifies through primary null ranks.'))
    for month,ii,jj in folds(d,development):
      ii=ii[d.parent_valid.iloc[ii].to_numpy()&np.isfinite(Y[ii]).all(axis=1)&np.isfinite(PH[ii])];jj=jj[d.parent_valid.iloc[jj].to_numpy()&np.isfinite(Y[jj]).all(axis=1)]
      if len(np.unique(dates[ii]))<40 or not len(jj):continue
      for name,added in har.items():
        cs=list(dict.fromkeys(VOL+added));X=d[cs].to_numpy(float);mu,res,st=fit_many(X[ii],(d.y_risk.iloc[ii].to_numpy()-PH[ii])[:,None],dates[ii],X[jj]);banks=donor_quantiles(d,ii,res,jj);rec=[]
        for key in keys.iloc[jj].unique():
          pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ids=jj[pos];bank=banks[key][:,0];center=PH[ids]+mu[pos,0];law=np.exp(center[:,None]+bank[None,:])*d.duration.iloc[ids].to_numpy()[:,None]/375;sc=score(law,QV[ids]);q=metrics(law,QV[ids],True);rvpred[name][ids]=law.mean(axis=1);f=pd.DataFrame(sc);f['qlike']=q['qlike'];f['case']=ids;f['day']=d.day.iloc[ids].to_numpy();f['clock']=d.clock.iloc[ids].to_numpy();f['horizon']=d.horizon.iloc[ids].to_numpy();f['model']=name;f['parent_qlike']=QV[ids]/np.exp(PH[ids])/ (d.duration.iloc[ids].to_numpy()/375)-np.log(QV[ids]/np.exp(PH[ids])/(d.duration.iloc[ids].to_numpy()/375))-1;out.append(f);rec.append(dict(case_ids=ids,mu=center,residual_quantiles=bank))
        save(f'laws/secondary/{stage}-{name}-{month}.json',dict(model=name,month=month,records=rec,normalized_logvariance=True));states.append(dict(month=month,model=name,kind='risk',columns=cs,training_case_ids=ii,**st))
      for name,added in sources.items():
        cs=list(dict.fromkeys(VOL+added));X=d[cs].to_numpy(float);mu,res,st=fit_many(X[ii],Y[ii]-eventparents[ii,:3],dates[ii],X[jj]);eventpred[name][jj]=np.clip(eventparents[jj,:3]+mu,.002,.998);states.append(dict(month=month,model=name,kind='event',columns=cs,training_case_ids=ii,**st))
      print('Secondary HAR/sources',stage,month,flush=True)
    scores=pd.concat(out,ignore_index=True);write('secondary/'+stage+'-HAR-scores.csv.gz',scores);np.savez_compressed(target('secondary/'+stage+'-forecasts.npz'),case_ids=d.case.to_numpy(),**{'variance_'+k:v for k,v in rvpred.items()},**{'events_'+k:v for k,v in eventpred.items()});save('secondary/'+stage+'-fits.json',states);m=primary(d)&d.day.le(DEV_END);validcase=set(d.loc[m,'case']);rank=scores[scores.case.isin(validcase)].groupby(['model','day']).qlike.mean().groupby('model').mean();chosen=rank.idxmin()
    if development:save('secondary/HAR-nomination.json',dict(utc=now(),before_confirmation_scoring=True,chosen=chosen,development_qlike=rank.to_dict(),primary_status='Secondary only; no promotion or inherited pvalue'))
    else:assert chosen==json.loads((OUT/'secondary/HAR-nomination.json').read_text())['chosen']
    print('HAR nomination',stage,chosen,flush=True)
if __name__=='__main__':
    run(True);run(False)
