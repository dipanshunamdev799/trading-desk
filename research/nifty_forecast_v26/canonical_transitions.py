"""Reproject H04 laws onto exact original V14 high-state definitions."""
import copy,joblib
from .forensic_common import *
from .transitions import normal_filter,NORMAL_ABS,MODELS
from .geometry import describe
from research.nifty_forecast_v25 import generate as original

def main():
    if (OUT/'transitions/canonical-transition-cases.csv.gz').exists():raise RuntimeError('Preserve completed canonical transition projection')
    prep=joblib.load(OUT/'database/preparation.joblib');frame=prep['frame'];old=joblib.load(V25/'models/preparation.joblib');states=old['states'];fits=json.loads((OUT/'transitions/gaussian-monthly-fits.json').read_text());r=frame.daily_log.to_numpy()
    original.SPECS['V26_Gaussian_EGARCH']=('zero','egarch','normal','hold')
    ref=pd.read_csv(V25/'reproduction/benchmark-cases.csv.gz');ref=ref[(ref.horizon.eq(5)&ref.model.eq('V23_distribution'))|(ref.horizon.eq(21)&ref.model.eq('V23_sign'))]
    v14=ROOT/'artifacts/nifty_forecast_v14/2026-11-25/run-001';cuts={h:pd.read_csv(v14/f'thresholds-{h}.csv',index_col=0,float_precision='round_trip') for h in [5,21]};targets={h:pd.read_csv(v14/f'targets-{h}.csv',index_col=0,float_precision='round_trip') for h in [5,21]}
    recipes=json.loads((OUT/'transitions/path-recipes.json').read_text());hashes={(q['day'],q['horizon'],q['model']):q['path_sha256'] for q in recipes};rows=[];supports=[];matched=0;thresholds=[]
    compensation=0.;truth_checks=0
    for count,(day,group) in enumerate(ref.groupby('day',sort=True)):
        i=frame.index.get_loc(day);s=states[i];month=day[:7];fit=fits[month];p=copy.deepcopy(fit['parameters']);start=int(fit['training'][0]);p['next_variance']=float(normal_filter(r[start:i]*100,p,p['initial'])[-1])/10000
        effective=copy.deepcopy(p);effective['mu']=p['mu']+p['alpha']*(.75-NORMAL_ABS)/(1-p['beta'])
        for lv in [-4.,0.,3.]:
            for z in [-3.,0.,3.]:
                correct=(1-p['beta'])*p['mu']+p['beta']*lv+p['alpha']*(abs(z)-NORMAL_ABS)+p['leverage']*z
                transformed=(1-p['beta'])*effective['mu']+p['beta']*lv+p['alpha']*(abs(z)-.75)+p['leverage']*z
                compensation=max(compensation,abs(correct-transformed))
        ss=copy.deepcopy(s);ss['process']['egarch']=effective;paths={};pathrecipes={}
        for name,state,key in [('Gaussian_EGARCH',ss,'V26_Gaussian_EGARCH'),('Student6_EGARCH',s,'zero_egarch_student'),('Student6_GJR',s,'zero_gjr_student'),('raw_IV_Student6',s,'zero_iv_student')]:paths[name],pathrecipes[name]=original.simulate(state,frame,i,key)
        for case in group.itertuples():
            h=int(case.horizon);reconstructed_anchor=original.trailing_risk(frame,i,h);reference=str(frame.index[i-1]);cut=float(cuts[h].at[reference,'high_risk']);assert np.isfinite(cut)
            targets_row=targets[h].loc[reference];anchor=float(targets_row.trailing_at_origin);assert abs(reconstructed_anchor-anchor)<2e-11
            ss=copy.deepcopy(s);iv=s['iv_sigma']*np.sqrt(252);ss['iv_sigma']=float(np.sqrt(.75*iv*iv+.25*reconstructed_anchor*reconstructed_anchor)/np.sqrt(252));paths['fixed75IV25RMS_Student6'],pathrecipes['fixed75IV25RMS_Student6']=original.simulate(ss,frame,i,'zero_iv_student')
            actual=describe(original.actual_path(frame,i,h));thresholds.append(dict(day=day,horizon=h,reference=reference,highcut=cut,training_paths=int(cuts[h].at[reference,'train_n']),last_mature=str(cuts[h].at[reference,'last_mature']),trailing_rms=anchor))
            for name in MODELS:
                assert pathrecipes[name]['path_sha256']==hashes[day,h,name];matched+=1;g=describe(paths[name][:,:h].astype(float))
                events=dict(expand25=(g['rv']>=1.25*anchor,actual['rv'][0]>=1.25*anchor),expand50=(g['rv']>=1.5*anchor,actual['rv'][0]>=1.5*anchor),contract20=(g['rv']<=.8*anchor,actual['rv'][0]<=.8*anchor),high_state=(g['rv']>=cut,actual['rv'][0]>=cut),enter_high=((anchor<cut)&(g['rv']>=cut),(anchor<cut)&(actual['rv'][0]>=cut)),persist_high=((g['firsthalf_rv']>=cut)&(g['lasthalf_rv']>=cut),(actual['firsthalf_rv'][0]>=cut)&(actual['lasthalf_rv'][0]>=cut)))
                row=dict(day=day,horizon=h,target=case.target,cohort=case.cohort,model=name,clock='native_0910',reference=reference,highcut=cut,trailing_rms=anchor,event_law=len(supports),enter_high_eligible=anchor<cut)
                for event,(pred,truth) in events.items():
                    prob=float(pred.mean());q=np.clip(prob,1e-5,1-1e-5);row.update({event+'_p':prob,event+'_event':bool(truth),event+'_brier':(prob-truth)**2,event+'_log_loss':float(-np.log(q if truth else 1-q))})
                    original_name=dict(expand25='event_expand',contract20='event_contract',high_state='event_high_state',enter_high='event_enter_high',persist_high='event_persist_high').get(event)
                    if original_name:
                        if pd.isna(targets_row[original_name]):
                            assert event=='enter_high' and not row['enter_high_eligible'];row[event+'_event']=np.nan;row[event+'_brier']=np.nan;row[event+'_log_loss']=np.nan
                        else:assert bool(truth)==bool(targets_row[original_name]),(day,h,event);truth_checks+=1
                rows.append(row);supports.append(np.stack([g['rv'],g['firsthalf_rv'],g['lasthalf_rv']]))
        if (count+1)%50==0:print('Canonical high-state projections',count+1,'/265',flush=True)
    table=pd.DataFrame(rows);write('transitions/canonical-transition-cases.csv.gz',table);write('transitions/canonical-highcut-by-origin.csv',pd.DataFrame(thresholds))
    np.savez_compressed(OUT/'transitions/transition-event-support.npz',fields=np.array(['rv','firsthalf_rv','lasthalf_rv'],dtype='U14'),values=np.stack(supports))
    summary=[]
    for (h,name),g in table.groupby(['horizon','model']):
        for target in ['expand25','expand50','contract20','high_state','enter_high','persist_high']:
            for scope,group in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')])]:
                t=group[group[target+'_event'].notna()];summary.append(dict(horizon=h,model=name,event=target,scope=scope,n=len(t),calendar_origins=len(group),event_rate=float(t[target+'_event'].mean()),mean_probability=float(t[target+'_p'].mean()),brier=float(t[target+'_brier'].mean()),log_loss=float(t[target+'_log_loss'].mean())))
    write('transitions/canonical-summary.csv',pd.DataFrame(summary));bounds=[]
    for h,g in table.groupby('horizon'):
        for event in ['expand25','expand50','contract20','high_state','enter_high','persist_high']:
            mat=g.pivot(index='day',columns='model',values=event+'_brier').sort_index();names=[k for k in MODELS if k!='Student6_EGARCH']
            for block in [21,42]:
                ci=block_intervals(mat.Student6_EGARCH.to_numpy()[:,None]-mat[names].to_numpy(),block,261126+h+block);ci['calendar_origins']=len(mat);ci['n']=mat[names].notna().sum().to_numpy();ci['model']=names;ci['reference']='Student6_EGARCH';ci['horizon']=h;ci['event']=event;bounds.append(ci)
    write('transitions/canonical-paired-intervals.csv.gz',pd.concat(bounds,ignore_index=True))
    save('transitions/canonical-receipt.json',dict(recorded_at_utc=now(),exact_joint_laws_reconstructed=matched,canonical_truth_checks=truth_checks,maximum_Gaussian_centering_identity_error=compensation,canonical_sources=[dict(file=str((v14/f'thresholds-{h}.csv').relative_to(ROOT)),sha256=sha(v14/f'thresholds-{h}.csv')) for h in [5,21]],definitions='CanonicalhighcutfromoriginalV14thresholdslookedupatpreviouscompletedreference. Canonicalpersist_highrequiresbothfuturehalvesabovehighcutonALLorigins,noinitialhighgate. Entryonlyscoredonoriginalinitiallowriskset,withNaNoutsideeligibility. SeparateV26eventbookuses252eligiblepool+initialhighconditionalpersistence; neverlabelsthatliteralolddefinition. Canonicalexpand>=/contract<=boundariesretained.',event_support='values[case.event_law,field,scenario],uniform1/1024weights. RV/halfRVsupportsallowexactnewthresholdprojectionwithoutrefit. FullOHLCrecipehashesmatchoriginalH04laws.',new_parameter_fits=0))
    print('Canonical transition projection complete:',matched,'exactlawhashes;',truth_checks,'originaleventtruthchecks.',flush=True)
if __name__=='__main__':main()
