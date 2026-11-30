"""Secondary genuine path-sign reflection; never a candidate selector."""
from .common import *
from .maths import *
from .fit import CELLS

def main():
    design=np.load(OUT/'models/designs.npz');pop=read_csv(OUT/'database/original-populations.csv');m=read_csv(OUT/'database/daily.csv',index_col=0);scales=read_csv(OUT/'registration-frozen-scales.csv').set_index('horizon');rows=[];checks=[]
    for j,day in enumerate(design['days']):
      bank=np.load(OUT/'parents'/f'{day}.npz');i=m.index.get_loc(day)
      for parent,clock,primary in CELLS:
       if not primary or not design[parent+'|'+clock+'|valid'][j]:continue
       p=bank[parent];ref=-p.copy();ref[:,:,1]=-p[:,:,2];ref[:,:,2]=-p[:,:,1];k=parent+'|'+clock;tt=np.load(OUT/'directions'/f'{day}-{parent}.npz');pr=design[k+'|prediction'][j];active=design[k+'|count'][j]>=40
       for h in PRIMARY:
        co=pop[pop.day.eq(day)&pop.horizon.eq(h)]
        if not len(co):continue
        aa=supports(ref,h);orig=supports(p,h);actual=actualC(m,i,h);ss=scales.loc[h,['up_scale','down_scale']].to_numpy(float);xy=np.c_[aa['upvar']/ss[0],aa['downvar']/ss[1]];D=cdist(xy,xy);checks.append(max(np.max(abs(aa['rv']-orig['rv'])),np.max(abs(aa['upvar']-orig['downvar'])),np.max(abs(aa['downvar']-orig['upvar']))))
        for model,slot in [('parent',1),('mean_sign',1),('budget',2)]:
         t=tt['mean_sign' if model=='parent' else model];g=gamma(pr,design[k+'|slopes'][j,slot]) if active and model!='parent' else 0.;w=weights(t,g);ep=energy_poly(ref,t,actual,h,ss,D);score=scorelaw(ref,w,actual,h,ss,energy_value=ep@np.array([1,g,g*g]));rows.append(dict(day=day,parent=parent,clock=clock,horizon=h,model=model,cohort=co.cohort.iloc[0],**score))
    write('scores/path-sign-reflection.csv.gz',pd.DataFrame(rows));save('verification/reflection.json',dict(rows=len(rows),max_RV_preservation_up_down_swap_error=max(checks),formula='NegatelogOHLCandswaphigh/low;RVunchangedandU/Dswappedperpath. Bothparentandchallengerreflected. Arithmeticexpectedreturnisnotnegatedexactlyunderlogreflection. Thisisasymmetriccontrol,notnewdataorqualification. Existing sign_reflection armmeanscoefficient-signreversal,distinctfromthisgenuinepathreflection.'));print('Genuine reflected jointlaw controls',len(rows),flush=True)

if __name__=='__main__':main()
