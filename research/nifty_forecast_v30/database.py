from .common import *
import copy,inspect,joblib
from scipy.special import ndtr,stdtrit
from research.nifty_forecast_v25 import generate as original
from research.nifty_forecast_v27.forensics import center_mu,normal_filter,NORMAL_ABS

def simulator():
    source=inspect.getsource(original.simulate).replace('path=np.empty((n,21,4));returns=np.empty((n,21))','path=np.empty((n,22,4));returns=np.empty((n,22))').replace('for k in range(21):','for k in range(22):')
    env=dict(original.__dict__);env['SPECS']=dict(original.SPECS,V30_Gaussian=('zero','egarch','normal','hold'))
    exec(compile(source,'V30-preserved-simulator22','exec'),env)
    return env['simulate'],source

def random22(i,n=1024):
    pieces=[]
    for j in range(int(np.ceil(n/1024))):
        p=original.common_random(i,1024,seed=j*1000003);rng=np.random.default_rng(SEED+i*313+j)
        normal=rng.normal(size=(1024,1));u=ndtr(normal).clip(1e-7,1-1e-7)
        extra=dict(normal=normal,uniform=u,student=stdtrit(6,u)*np.sqrt(4/6),donors=rng.random((1024,1)),random_states=rng.normal(size=(1024,1,4)))
        pieces.append({k:np.concatenate([p[k],extra[k]],axis=1) for k in extra})
    return {k:np.concatenate([p[k] for p in pieces],axis=0)[:n] for k in pieces[0]}|dict(seed=original.common_random(i,1024)['seed'])

def main():
    assert (OUT/'registration.json').exists()
    save('registration-clarification-before-fitting.json',dict(utc=now(),shared_path_training_targets={'H1':'C5 amplitude','H2':'C21 log(front5meanvariance/back16meanvariance) residual plusH1amplitude','H3':'H1C5amplitudewithfixed/past-onlydecay','H4':'C5amplitude','H5':'C21down/up semivariance ratio','H6':'H1amplitude determinesgamma'},reason='One jointpath law at eachorigin/clock/parent, not independently fitted incompatible5/21 corrections',fitting_started=False))
    frame=joblib.load(V26/'database/preparation.joblib')['frame'];states=joblib.load(V25/'models/preparation.joblib')['states'];fits=json.loads((V26/'transitions/gaussian-monthly-fits.json').read_text())
    pop=read_csv(V26/'reproduction/endpoint-cases.csv.gz');pop=pop[((pop.horizon==5)&(pop.model=='V23_direction'))|((pop.horizon==21)&(pop.model=='V23_sign'))][['day','horizon','cohort','target']].drop_duplicates()
    write('database/original-populations.csv',pop)
    f=read_csv(V29/'database/clock-snapshots.csv.gz');hf=read_csv(V27/'database/daily-realized-measures.csv',index_col=0);m=read_csv(V25/'database/daily-observations.csv',index_col=0)
    minute=np.load(V26/'database/intraday-minute-quotes.npz');minute_days=minute['days'];minute_eligible=minute['eligible']&~minute['conflicting'];minute_closes=minute['close_utc_ns'];complete=f[f.clock.eq('preauction_0855')].copy();complete['clock']='1815';complete['decision_ns']=[stamp(d,'18:15') for d in complete.day]
    for j,q in complete.iterrows():
        d=q.day;i=m.index.get_loc(d);past=hf.rv_1.iloc[max(0,i-60):i].to_numpy() if 'rv_1' in hf else m.intraday_rv_1.iloc[max(0,i-60):i].to_numpy()**2
        rv=float(hf.rv_1.loc[d]) if 'rv_1' in hf else float(m.intraday_rv_1.loc[d]**2)
        sd=m.trailing_sigma.loc[d];op=m.open.loc[d];cl=m.close.loc[d];prev=m.previous_close.loc[d]
        complete.loc[j,['mark','known_move','gap_z','trend_z','reversal_z','prefix_high','prefix_low','prefix_rv','log_rv_ratio','available','last_bar_close_ns']]=[cl,np.log(cl/prev) if prev>0 else np.nan,np.log(op/prev)/sd if sd>0 else np.nan,np.log(cl/op)/sd if sd>0 else np.nan,np.log(cl/np.sqrt(m.high.loc[d]*m.low.loc[d]))/sd if sd>0 else np.nan,m.high.loc[d],m.low.loc[d],rv,np.log(max(rv,1e-10)/max(np.nanmedian(past),1e-10)) if len(past)>=40 else np.nan,i>0,int(minute_closes[(minute_days==d)&minute_eligible].max())]
    f=pd.concat([f,complete],ignore_index=True);write('database/clock-snapshots.csv.gz',f)
    # Carryforward exact historical options proxies; no intraday optionquotes.
    write('database/daily.csv',m.reset_index());write('database/hf-measures.csv',hf.reset_index())
    sim,source=simulator();target('database/simulator22.py.txt').write_text(source,encoding='utf-8')
    oldhash=read_csv(V28/'risk/path-hashes.csv');expected=oldhash[oldhash.model.isin(['Gaussian_EGARCH','raw_IV'])].set_index(['day','model']).path_sha256.to_dict();receipts=[]
    for num,day in enumerate(sorted(pop.day.unique())):
        i=frame.index.get_loc(day);s=states[i];G=fits[day[:7]]['parameters'];gv=float(normal_filter(100*frame.daily_log.to_numpy()[int(fits[day[:7]]['training'][0]):i],G,G['initial'])[-1])/1e4
        ss=copy.deepcopy(s);ss['process']['egarch']=dict(mu=center_mu(G,NORMAL_ABS),beta=G['beta'],alpha=G['alpha'],leverage=G['leverage'],next_variance=gv)
        panel=random22(i);stored={}
        for parent,st,name in [('Gaussian_EGARCH',ss,'V30_Gaussian'),('raw_IV',s,'zero_iv_student'),('Student_EGARCH',s,'zero_egarch_student'),('Student_GJR',s,'zero_gjr_student')]:
            path,rec=sim(st,frame,i,name,random=panel);prefix=hashlib.sha256(np.ascontiguousarray(path[:,:21]).tobytes()).hexdigest()
            if parent in ['Gaussian_EGARCH','raw_IV']:assert prefix==expected[day,parent],(day,parent)
            stored[parent]=path;receipts.append(dict(day=day,parent=parent,i=i,source_prefix21_sha256=prefix,extended_sha256=rec['path_sha256'],exact_protected_prefix=parent in ['Gaussian_EGARCH','raw_IV'],gaussian_state=gv,training_last=int(max(s['training']))))
        np.savez_compressed(target('parents/'+day+'.npz'),**stored)
        if num%50==0:
            # Nested2048simulationcheck saved, first1024 must remain byteidentical.
            extra={}
            for parent,st,name in [('Gaussian_EGARCH',ss,'V30_Gaussian'),('raw_IV',s,'zero_iv_student')]:
                pp,_=sim(st,frame,i,name,n=2048,random=random22(i,2048));assert np.array_equal(pp[:1024],stored[parent]);extra[parent]=pp
            np.savez_compressed(target('convergence/'+day+'.npz'),**extra)
        if (num+1)%40==0:print('Exact22session parent origins',num+1,flush=True)
    write('parents/receipts.csv',pd.DataFrame(receipts))
    save('database/receipt.json',dict(created=now(),sessions=len(m),origins=pop.groupby('horizon').size().to_dict(),exact_parent_hashes=2*pop.day.nunique(),extension='Original21scenariosbyteidentical; independent22ndinnovation/donor appended. Nested2048checkatpredeclared every50thorigin.',minute_buffer_seconds=60,complete_clock='18:15 currentcompletecash/HF; optionsstillprior08:55 source',no_volume_VWAP_orderflow=True,all_primary_dates=[m.index.min(),m.index.max()]))

if __name__=='__main__':main()
