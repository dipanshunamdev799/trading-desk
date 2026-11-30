"""Prequential geometry predictions and coherent original-horizon path laws."""
import gzip,joblib
from .common import *
from .database import eligible
from .geometry import describe,events,CONTINUOUS
from .models import predict,ARMS
from .laws import Law,score,store,load,piece
from research.nifty_forecast_v25.generate import simulate as old_simulate

def geometry_score(g,w,actual,h,anchor,cut):
    out={}
    for k in CONTINUOUS:
        law=Law.build(g[k],w);mean=law.moments()[0];lo,hi=law.quantiles([.1,.9]);y=actual[k][0]
        out.update({k+'_mean':mean,k+'_actual':y,k+'_crps':law.crps(y),k+'_mae':abs(mean-y),k+'_cover80':int(lo<=y<=hi),k+'_width80':hi-lo})
    ev=events(g,h,anchor,cut);truth=events(actual,h,anchor,cut)
    for k,v in ev.items():
        p=float(w@v);y=bool(truth[k][0]);prob=np.clip(p,EPS,1-EPS)
        out.update({k+'_p':p,k+'_event':y,k+'_brier':(p-y)**2,k+'_log_loss':float(-np.log(prob if y else 1-prob))})
    out['enter_high_eligible']=anchor<cut;out['persist_high_eligible']=anchor>=cut
    ratio=(actual['rv'][0]/max(out['rv_mean'],1e-8))**2;out['variance_qlike']=ratio-np.log(ratio)-1
    scale=anchor*np.sqrt(h/252)
    fields=['terminal','rv','range','drawdown','efficiency','variance_hhi'];norm=np.array([scale,anchor,scale,scale,1.,1.])
    z=np.column_stack([g[k] for k in fields])/norm;y=np.array([actual[k][0] for k in fields])/norm
    variogram=0
    for j in range(len(fields)):
        for k in range(j):variogram+=(w@np.sqrt(abs(z[:,j]-z[:,k]))-np.sqrt(abs(y[j]-y[k])))**2
    out['joint_variogram']=float(variogram/15)
    return out

def sign_weights(path,w,p):
    positive=path[:,-1,3]>0;negative=path[:,-1,3]<0;zero=~(positive|negative);zp=w[zero].sum();pp=w[positive].sum();pn=w[negative].sum()
    if p>1-zp+1e-12 or (p>0 and pp<=0) or (1-zp-p>0 and pn<=0):return w,'infeasible_missing_sign_support_identity'
    v=w.copy();v[positive]*=p/max(pp,1e-30);v[negative]*=(1-zp-p)/max(pn,1e-30)
    return v,'exact_sign_mass_projection'

def main():
    if (OUT/'primary/cases.csv.gz').exists():raise RuntimeError('Preserve completed V26 primary experiment')
    prep=joblib.load(OUT/'database/preparation.joblib');f=prep['frame'];data=prep['datasets']
    refs=pd.read_csv(OUT/'reproduction/endpoint-cases.csv.gz');refs=refs[(refs.horizon.eq(5)&refs.model.eq('V23_direction'))|(refs.horizon.eq(21)&refs.model.eq('V23_sign'))]
    book=load('reproduction/endpoint-laws.npz');old=joblib.load(V25/'models/preparation.joblib')['states']
    primary=[];laws=[];geo=[];first=[];states={};recipes=[];kept={};draws=1024
    for h,d in data.items():
        cases=refs[refs.horizon.eq(h)].set_index('day');states[h]={}
        for i in np.flatnonzero(d['valid']):
            tr=eligible(d,i)
            if len(tr)<34:continue
            day=str(d['days'][i]);paths,meta=predict(d,i,draws);states[h][i]=meta
            highcut=float(np.quantile(d['geometry']['rv'][tr],.75));anchor=d['anchor'][i]
            for name,p in paths.items():
                g=describe(p);ev=events(g,h,anchor,highcut)
                first.append(dict(day=day,origin_index=i,horizon=h,model=name,issue_ns=int(d['issue'][i]),snapshot_ns=int(d['snapshot'][i]),latest_mature_ns=int(d['mature'][tr+h-1].max()),training_paths=len(tr),**{k+'_pred':float(v.mean()) for k,v in g.items() if k in CONTINUOUS or k=='terminal'},**{k+'_p':float(v.mean()) for k,v in ev.items()}))
            if day not in cases.index:continue
            reference=cases.loc[day];parent=piece(book,int(reference.law));actual=describe(d['paths'][i:i+1]);weights={name:np.full(draws,1/draws) for name in paths}
            gjr,gjrr=old_simulate(old[i],f,i,'zero_gjr_student',draws);paths['zero_gjr_control']=gjr[:,:h];weights['zero_gjr_control']=np.full(draws,1/draws)
            paths['direct_sign_joint']=paths['geometry_tilt'];weights['direct_sign_joint'],status=sign_weights(paths['direct_sign_joint'],weights['geometry_tilt'],parent.positive())
            paths['conservative_path_mixture']=np.concatenate([paths['zero_gjr_control'],paths['geometry_tilt']]);weights['conservative_path_mixture']=np.r_[np.full(draws,.75/draws),np.full(draws,.25/draws)]
            recipes.append(dict(day=day,horizon=h,origin=i,training=tr,fit=meta['fit'],models=meta['recipes'],extra=dict(zero_gjr_source_recipe=gjrr,direct_parent_law=int(reference.law),sign_status=status,mixture=[.75,.25])))
            for name,p in paths.items():
                w=weights[name];law=Law.build(np.expm1(p[:,-1,3].astype(float)),w)
                primary.append(dict(day=day,horizon=h,target=reference.target,cohort=reference.cohort,clock='native_0910',model=name,law=len(laws),issue_ns=int(reference.issue_ns),mature_ns=int(reference.mature_ns),last_mature_ns=int(d['mature'][tr+h-1].max()),**score(law,float(reference.actual),h)));laws.append(law)
                g=describe(p);geo.append(dict(day=day,horizon=h,model=name,target=reference.target,cohort=reference.cohort,anchor=anchor,highcut=highcut,**geometry_score(g,w,actual,h,anchor,highcut)))
                if name in ['unconditional_joint','geometry_tilt','independent_scale_shape']:
                    kept.setdefault((h,name),[]).append((day,p))
            if len(primary)%750==0:print('Primarygeometrylaws:',len(primary),flush=True)
        print('Completedgeometryhorizon',h,'originalorigins',len(cases),flush=True)
    write('primary/cases.csv.gz',pd.DataFrame(primary));store('primary/laws.npz',laws);write('primary/path-cases.csv.gz',pd.DataFrame(geo));write('models/chronological-geometry-predictions.csv.gz',pd.DataFrame(first))
    with gzip.open(OUT/'models/fitted-states.json.gz','wt',encoding='utf-8') as z:json.dump(clean(states),z)
    with gzip.open(OUT/'primary/path-recipes.json.gz','wt',encoding='utf-8') as z:json.dump(clean(recipes),z)
    for (h,name),items in kept.items():np.savez_compressed(OUT/f'primary/joint-{h}-{name}.npz',days=np.array([d for d,p in items]),ohlc_log_relative=np.stack([p for d,p in items]))
    save('primary/contract.json',dict(recorded_at_utc=now(),endpoint_laws=len(primary),original_horizons=[5,21],model_ids=ARMS+['zero_gjr_control','direct_sign_joint','conservative_path_mixture'],draws=draws,support='Full OHLC finite laws; native09:10 with08:55sourceinputs. Directsignweighting and conservative concatenation use exactlysame support/weights for every risk/endpoint projection. H-specific historical donors produce coherent laws within eachhorizon; independent5/21retrievals are not claimed toshare a21-sessioncross-horizonprefix.',weights='Allprimaryempiricaldrawlawsuniform1/1024; directsignlawpreservessupportandmatchesparentpwhenfeasible; mixture2048weights.75/1024and.25/1024. Exactweightedfinite-lawCRPS throughout.',scale_shape='Joint pathscaling is donorOHLC*originRMS/donororiginRMS; preservesdonorfutureriskratio/shape dependence. IndependentarmresamplesfutureRMSratioandnormalizedshape independently. Fixedscalearm is explicitdegeneratefutureRV approximation, not leakage ofrecipientfutureRV.',first_stage='Every geometryprediction is fitted/retrieved atits ownhistoricaloriginwithfullymatureddonorpaths. Originalendpointstackers mayuseonlythisdatedpredictionarchive,neveractualgeometry.',no_selection='Fixedmodelpanel,shrinkage,kernelbandwidth,penalties,seeds anddrawcounts. No modelpromotedonretrospectivepointleaders.'))
    print('V26primarycomplete:',len(primary),'endpointandjointpathlaws;',len(first),'chronologicalgeometrypredictions.',flush=True)
if __name__=='__main__':main()
