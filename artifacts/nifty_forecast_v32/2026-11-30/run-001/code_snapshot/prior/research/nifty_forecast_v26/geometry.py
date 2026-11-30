"""Homogeneous log-path geometry alongside unchanged legacy arithmetic risk units."""
import numpy as np
CONTINUOUS=['rv','range','drawdown','recovery','path_high','path_low','efficiency','signed_efficiency','normalized_range','normalized_drawdown','excursion_imbalance','positive_fraction','negative_fraction','longest_run_fraction','direction_change_fraction','variance_hhi','largest_variance_share','top2_variance_share','downside_variance_share','overnight_variance_share','above_origin_fraction','below_origin_fraction','high_time_fraction','low_time_fraction','recovery_duration_fraction','firstweek_variation_share','up_first_passage_fraction','down_first_passage_fraction']
TILT=['efficiency','normalized_range','variance_hhi']
def describe(path):
    p=np.asarray(path,float);n,h,_=p.shape;c=p[:,:,3];prev=np.c_[np.zeros(n),c[:,:-1]];r=c-prev;gap=p[:,:,0]-prev;regular=c-p[:,:,0]
    sq=r*r;ss=sq.sum(axis=1);av=abs(r).sum(axis=1);scale=np.sqrt(ss);safe=np.maximum(scale,1e-12);shares=sq/np.maximum(ss[:,None],1e-24)
    cp=np.c_[np.zeros(n),c];peak=np.maximum.accumulate(cp,axis=1);dd=peak-cp;trough=dd.argmax(axis=1);maxdd=dd.max(axis=1)
    duration=np.zeros(n);censored=np.zeros(n,bool);longest=np.zeros(n);run=np.zeros(n);last=np.zeros(n)
    for k in range(h):
        sign=np.sign(r[:,k]);run=np.where((sign==last)&(sign!=0),run+1,np.where(sign!=0,1,0));longest=np.maximum(longest,run);last=sign
    for j in range(n):
        t=trough[j]
        if t==0:duration[j]=0;continue
        hits=np.flatnonzero(cp[j,t:]>=peak[j,t]-1e-14);duration[j]=int(hits[0]) if len(hits) else h+1-t;censored[j]=len(hits)==0
    up=np.maximum(0,p[:,:,1].max(axis=1));down=np.maximum(0,-p[:,:,2].min(axis=1));sign=np.sign(r)
    first=c[:,min(5,h)-1];total=c[:,-1]
    barrier=.015 if h==5 else .04;uphits=p[:,:,1]>=np.log1p(barrier);downhits=p[:,:,2]<=np.log1p(-barrier)
    upfirst=np.where(uphits.any(axis=1),uphits.argmax(axis=1)+1,h+1);downfirst=np.where(downhits.any(axis=1),downhits.argmax(axis=1)+1,h+1)
    ans=dict(terminal=np.expm1(total),log_terminal=total,absolute_terminal=abs(np.expm1(total)),rv=np.sqrt(252*ss/h),realized_variance=252*ss/h,
        range=np.exp(p[:,:,1]).max(axis=1)-np.exp(p[:,:,2]).min(axis=1),drawdown=(1-np.exp(-dd)).max(axis=1),recovery=np.expm1(cp-np.minimum.accumulate(cp,axis=1)).max(axis=1),path_high=np.expm1(p[:,:,1].max(axis=1)),path_low=np.expm1(p[:,:,2].min(axis=1)),
        efficiency=np.divide(abs(total),av,out=np.zeros(n),where=av>0),signed_efficiency=np.divide(total,av,out=np.zeros(n),where=av>0),normalized_range=(p[:,:,1].max(axis=1)-p[:,:,2].min(axis=1))/safe,normalized_drawdown=maxdd/safe,
        excursion_imbalance=np.divide(up-down,up+down,out=np.zeros(n),where=up+down>0),positive_fraction=(r>0).mean(axis=1),negative_fraction=(r<0).mean(axis=1),longest_run_fraction=longest/h,
        direction_changes=((sign[:,1:]*sign[:,:-1])<0).sum(axis=1),direction_change_fraction=((sign[:,1:]*sign[:,:-1])<0).mean(axis=1),variance_hhi=(shares*shares).sum(axis=1),largest_variance_share=shares.max(axis=1),top2_variance_share=np.sort(shares,axis=1)[:,-2:].sum(axis=1),
        downside_variance_share=np.where(r<0,sq,0).sum(axis=1)/np.maximum(ss,1e-24),upside_semivariance=252*np.where(r>0,sq,0).mean(axis=1),downside_semivariance=252*np.where(r<0,sq,0).mean(axis=1),
        overnight_variance_share=(gap*gap).sum(axis=1)/np.maximum((gap*gap+regular*regular).sum(axis=1),1e-24),overnight_cross_term=2*(gap*regular).sum(axis=1),
        above_origin_fraction=(c>0).mean(axis=1),below_origin_fraction=(c<0).mean(axis=1),high_time_fraction=(p[:,:,1].argmax(axis=1)+1)/h,low_time_fraction=(p[:,:,2].argmin(axis=1)+1)/h,recovery_duration_fraction=duration/h,
        firstweek_variation_share=abs(first)/np.maximum(av,1e-24),firstweek_log_return=first,firstweek_endpoint_fraction=np.divide(first,total,out=np.full(n,np.nan),where=abs(total)>1e-8),total_absolute_log_variation=av,zero_variation=ss==0,recovery_censored=censored,drawdown_trough_session=trough,max_upside_excursion=np.maximum(0,np.expm1(up)),max_downside_excursion=np.maximum(0,-np.expm1(-down)),largest_daily_variance=sq.max(axis=1),up_first_passage=upfirst,down_first_passage=downfirst,up_first_passage_fraction=upfirst/(h+1),down_first_passage_fraction=downfirst/(h+1),
        firsthalf_rv=np.sqrt(252*np.mean(sq[:,:max(1,h//2)],axis=1)),lasthalf_rv=np.sqrt(252*np.mean(sq[:,max(1,h//2):],axis=1)))
    return ans

def events(g,h,anchor,highcut):
    scale=anchor*np.sqrt(h/252);barrier=.015 if h==5 else .04
    return dict(expand25=g['rv']>1.25*anchor,expand50=g['rv']>1.5*anchor,contract20=g['rv']<.8*anchor,high_state=g['rv']>=highcut,
        enter_high=(anchor<highcut)&(g['rv']>=highcut),persist_high=(anchor>=highcut)&(g['firsthalf_rv']>=highcut)&(g['lasthalf_rv']>=highcut),
        high_efficiency=g['efficiency']>=.5,low_efficiency=g['efficiency']<=.2,persistent_up=(g['efficiency']>=.5)&(g['terminal']>0),persistent_down=(g['efficiency']>=.5)&(g['terminal']<0),
        rough=g['direction_change_fraction']>=.65,round_trip=(g['normalized_range']>=2)&(g['efficiency']<=.2),recovery=(g['path_low']<=np.expm1(-.5*scale))&(g['terminal']>=0),
        concentrated=(g['largest_variance_share']>=.5)|(g['top2_variance_share']>=.7),up_touch=g['path_high']>=barrier,down_touch=g['path_low']<=-barrier)

def localize(p):return p-np.c_[np.zeros(len(p)),p[:,:-1,3]][:,:,None]
def accumulate(local):return local+np.c_[np.zeros(len(local)),np.cumsum(local[:,:-1,3],axis=1)][:,:,None]
