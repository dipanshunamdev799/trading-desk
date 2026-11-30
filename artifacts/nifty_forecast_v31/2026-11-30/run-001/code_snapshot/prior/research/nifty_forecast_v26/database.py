"""Frozen official paths, matured geometry labels and origin-only features."""
import joblib,sqlite3
from .common import *
from .geometry import describe

FEATURES=['log_rms','iv_ratio','momentum5','momentum21','past_efficiency21','past_variance_hhi21','domestic_rotation_finance','eq500_spread5','FII_index_futures_d21','index_futures_detail_hhi_z','reaction_mean','allEQ_advance','contribution_hhi']
GROUPS=dict(volatility=[0,1],momentum=[2,3,4],positioning=[8,9],breadth=[6,7,11,12],joint=list(range(len(FEATURES))))
def endogenous(f):
    f=f.copy()
    r=f.daily_log;sq=r*r
    f['momentum5']=r.shift().rolling(5).sum();f['momentum21']=r.shift().rolling(21).sum()
    f['past_efficiency21']=abs(f.momentum21)/r.abs().shift().rolling(21).sum()
    f['past_variance_hhi21']=sq.shift().rolling(21).apply(lambda z:np.square(z/z.sum()).sum() if z.sum()>0 else 0,raw=True)
    return f

def build_frame():
    f=pd.read_csv(V25/'database/daily-observations.csv',index_col=0);assert len(f)==466 and f.index.min()>=FIRST and f.index.max()==FREEZE
    f=endogenous(f)
    f['contribution_hhi']=np.nan
    contrib=pd.read_csv(V25/'database/dated-constituent-contribution-proxies.csv.gz');w=contrib.contribution_proxy.abs();tot=w.groupby(contrib.day).transform('sum');contrib['share2']=(w/tot).pow(2)
    concentration=contrib.groupby('day').share2.sum(min_count=1);f['contribution_hhi']=concentration.reindex(f.index).shift()
    return f

def paths_from_frame(f,h):
    values=f[['open','high','low','close']].to_numpy(float);ref=f.previous_close.to_numpy();p=np.full((len(f),h,4),np.nan)
    for i in range(1,len(f)-h+1):p[i]=np.log(values[i:i+h]/ref[i])
    return p

def make_dataset(f,h,path_override=None):
    p=paths_from_frame(f,h) if path_override is None else path_override
    r=f.daily_log.to_numpy();prior=np.array([np.sqrt(252*np.mean(r[i-h:i]**2)) if i>=h and np.isfinite(r[i-h:i]).all() else np.nan for i in range(len(f))])
    x=f.copy();x['log_rms']=np.log(np.maximum(prior,.001));x['iv_ratio']=x.iv_prev/np.maximum(prior,.001)
    feature=x[FEATURES].to_numpy(float);valid=np.isfinite(p).all(axis=(1,2))&np.isfinite(prior)&(np.arange(len(f))>=21)
    g={k:np.full(len(f),np.nan) for k in describe(p[valid]).keys()}
    for k,v in describe(p[valid]).items():g[k][valid]=v
    return dict(h=h,days=f.index.to_numpy(),paths=p,geometry=g,x=feature,anchor=prior,valid=valid,issue=f.issue_ns.to_numpy(np.int64),snapshot=f.snapshot_ns.to_numpy(np.int64),mature=f.mature_ns.to_numpy(np.int64))

def eligible(d,i):
    h=d['h'];a=np.arange(len(d['days']));return np.flatnonzero(d['valid']&(a+h<=i)&(d['mature'][np.minimum(a+h-1,len(a)-1)]<d['snapshot'][i]))[-252:]

def main(refresh=False):
    if (OUT/'database/preparation.joblib').exists() and not refresh:raise RuntimeError('Preserve completed geometry database')
    f=build_frame();datasets={h:make_dataset(f,h) for h in [5,21]};rows=[]
    for h,d in datasets.items():
        for i in np.flatnonzero(d['valid']):rows.append(dict(day=d['days'][i],horizon=h,target=d['days'][i+h-1],issue_ns=d['issue'][i],mature_ns=d['mature'][i+h-1],anchor=d['anchor'][i],**{k:v[i] for k,v in d['geometry'].items()}))
        np.savez_compressed(OUT/f'database/official-paths-{h}.npz',days=d['days'],ohlc_log=d['paths'],valid=d['valid']) if (OUT/'database').exists() else None
    write('database/geometry-labels.csv.gz',pd.DataFrame(rows));write('database/origin-features.csv',f.reset_index()[['day',* [k for k in FEATURES if k in f]]])
    p=OUT/'database/preparation.joblib';p.parent.mkdir(parents=True,exist_ok=True);joblib.dump(dict(frame=f,datasets=datasets),p,compress=3)
    for h,d in datasets.items():np.savez_compressed(OUT/f'database/official-paths-{h}.npz',days=d['days'],ohlc_log=d['paths'],valid=d['valid'])
    with sqlite3.connect(OUT/'database/path-geometry.sqlite') as con:pd.DataFrame(rows).to_sql('geometry_labels',con,if_exists='replace',index=False)
    sources=[V25/'database/daily-observations.csv',V25/'database/dated-constituent-contribution-proxies.csv.gz']
    save('database/contract.json',dict(recorded_at_utc=now(),observations=len(f),label_counts={h:int(d['valid'].sum()) for h,d in datasets.items()},features=FEATURES,groups=GROUPS,sources=[dict(file=str(p.relative_to(ROOT)),sha256=sha(p)) for p in sources],geometry='Dimensionless range/drawdown use log excursions divided by sqrt(sum daily logreturn²), not annualizedRV without horizon correction. Exact priorpoint risk arithmetic range/drawdown definitions retained separately.',overnight='Share=gap²/(gap²+regular²); totalclosevariance additionally has a cross term, so no false additive share claim.',timing='High/low/firstpassage are session-level only. Recoveryduration uses closing marks frommaxclose-drawdowntrough topriorpeak; censorflagduration recordedthroughsentinel. No intrabarordering.',zero='Zero variation =>efficiency0; normalizedrisk uses1e-12floor; endpointfractionundefinedwhen|terminal log|<=1e-8 andnotranked asprimaryscore.',eligibility='All h labels includinggeometry mature18:00 IST aftertheir lastsession, strictlybeforeorigin08:55snapshot. Noactualfuturegeometry feature or fitted state.',frozen='Reusehash-pinned official2025–Nov17daily source validated inV25; newcompletedobservations belongonlyoperational lane.'))
    print('Geometrydatabasecomplete:',{h:int(d['valid'].sum()) for h,d in datasets.items()},flush=True)
if __name__=='__main__':
    import sys
    main('--complete-geometry-definitions' in sys.argv)
