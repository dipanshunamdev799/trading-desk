from .common import *
from .core import MODELS
from research.nifty_forecast_v31.summarize import ci
def contrast(t,b,metric='rv_crps'):
 t=t.set_index('day');b=b.set_index('day').reindex(t.index);diff=b[metric]-t[metric];l21,u21=ci(diff,21);l42,u42=ci(diff,42);return dict(gain=diff.mean(),low21=l21,high21=u21,low42=l42,high42=u42,later_gain=diff[t.cohort.eq('later')].mean())
def main():
 d=pd.concat([read_csv(OUT/'scores/static.csv.gz'),read_csv(OUT/'scores/conditional.csv.gz')],ignore_index=True);iv=read_csv(OUT/'comparison/paired-intervals.csv');null=read_csv(OUT/'validation/nulls.csv');conv=read_csv(OUT/'comparison/convergence-gains.csv');ranks=[];ver=[];contrasts=[]
 families={'H1':[m for m in MODELS if m.startswith(('B1','B3','B4'))],'H2':[m for m in MODELS if m.startswith('B2')],'H3':['conditional_B3']}
 for hypothesis,models in families.items():
  actual=iv[iv.representation.eq('marginal')&iv.metric.eq('rv_crps')&iv.model.isin(models)];best=actual.sort_values('gain',ascending=False).iloc[0];nw=null[null.model.isin(models)].groupby('world')['gain_vs_best_static' if hypothesis=='H3' else 'gain'].max()
  if hypothesis=='H3':
   gains=[]
   for q in actual.itertuples():
    g=d[d.representation.eq('marginal')&d.parent.eq(q.parent)&d.clock.eq(q.clock)&d.horizon.eq(q.horizon)];t=g[g.model.eq(q.model)];gains.append(min(contrast(t,g[g.model.eq(m)])['gain'] for m in MODELS))
   selected_gain=max(gains)
  else:selected_gain=best.gain
  rank=(1+int((nw>=selected_gain).sum()))/100;ranks.append(dict(hypothesis=hypothesis,selected_gain=selected_gain,rank=rank,worlds=99))
  for q in actual.itertuples():
   g=d[d.representation.eq('marginal')&d.parent.eq(q.parent)&d.clock.eq(q.clock)&d.horizon.eq(q.horizon)];t=g[g.model.eq(q.model)];b=g[g.model.eq('B0')];sp='raw_IV' if q.horizon==5 else ('Gaussian_EGARCH' if q.clock=='1500' else 'refreshed_Gaussian');strong=d[d.representation.eq('marginal')&d.parent.eq(sp)&d.clock.eq(q.clock)&d.horizon.eq(q.horizon)&d.model.eq('B0')];s=contrast(t,strong);fixed=[contrast(t,g[g.model.eq(m)]) for m in MODELS] if hypothesis=='H3' else []
   for model in MODELS:
    if hypothesis=='H3':contrasts.append(dict(parent=q.parent,clock=q.clock,horizon=q.horizon,comparator=model,**contrast(t,g[g.model.eq(model)])))
   high=conv[conv.representation.eq('marginal')&conv.parent.eq(q.parent)&conv.clock.eq(q.clock)&conv.horizon.eq(q.horizon)&conv.model.eq(q.model)&conv.scenarios.eq(8192)].iloc[0];cal=all(abs(t['cover'+str(x)].mean()-x/100)<=abs(b['cover'+str(x)].mean()-x/100)+.02 for x in [80,90]);width=t.width80.mean()<=1.25*b.width80.mean()
   checks=dict(practical=q.gain>=.0005,later=q.later_gain>0,block21=q.low21>0,block42=q.low42>0,phases=q.positive_phase_fraction>=.6,strong=s['gain']>=.0005 and s['low21']>0 and s['low42']>0,static=all(x['gain']>=.0005 and x['low21']>0 and x['low42']>0 for x in fixed),calibration=cal,width=width,null=rank<=.05,numerical=high.gain>0 and high.later_gain>0 and abs(high.gain-q.gain)<.00025,dispersion_guard=(t.interval80.mean()<=b.interval80.mean()) if hypothesis=='H2' else True)
   ver.append(dict(hypothesis=hypothesis,parent=q.parent,clock=q.clock,horizon=q.horizon,model=q.model,gain=q.gain,all_gates_pass=all(checks.values()),failed_gates=','.join(k for k,v in checks.items() if not v),**checks))
 jointnull=read_csv(OUT/'validation/joint-nulls.csv');jointver=[];scales=read_csv(V31/'registration-frozen-scales.csv').set_index('horizon')
 for hypothesis,models in families.items():
  a=iv[iv.representation.eq('joint')&iv.metric.eq('rv_crps')&iv.model.isin(models)];nw=jointnull[jointnull.model.isin(models)].groupby('world')['gain_vs_best_static' if hypothesis=='H3' else 'gain'].max();actualbest=a.gain.max()
  if hypothesis=='H3':
   gg=[]
   for qq in a.itertuples():
    gd=d[d.representation.eq('joint')&d.parent.eq(qq.parent)&d.clock.eq(qq.clock)&d.horizon.eq(qq.horizon)];tt=gd[gd.model.eq(qq.model)];gg.append(min(contrast(tt,gd[gd.model.eq(mm)])['gain'] for mm in MODELS))
   actualbest=max(gg)
  rank=(1+int((nw>=actualbest).sum()))/100;ranks.append(dict(hypothesis='JOINT_'+hypothesis,selected_gain=actualbest,rank=rank,worlds=99))
  for q in a.itertuples():
   g=d[d.representation.eq('joint')&d.parent.eq(q.parent)&d.clock.eq(q.clock)&d.horizon.eq(q.horizon)];t=g[g.model.eq(q.model)];b=g[g.model.eq('B0')];j=contrast(t,b,'joint');down=contrast(t,b,'down_crps');ep=contrast(t,b,'endpoint_crps');jointver.append(dict(hypothesis=hypothesis,parent=q.parent,clock=q.clock,horizon=q.horizon,model=q.model,rv_gain=q.gain,joint_gain=j['gain'],both_practical=q.gain>=.0005 and j['gain']>=.01,downside_guard=down['gain']>=-.01*scales.loc[q.horizon,'down_scale'],endpoint_guard=ep['gain']>=-.0001,rank=rank,qualification='NojointcandidateunlessallprimaryRV+jointpracticalandguardrails; marginalqualificationdoesnottransfer'))
 allnull=pd.concat([null,jointnull],ignore_index=True);observed=iv[iv.metric.eq('rv_crps')&iv.model.isin(sum(families.values(),[]))].gain.max();w=allnull[allnull.model.isin(sum(families.values(),[]))].groupby('world').gain.max();ranks.append(dict(hypothesis='GLOBAL_RV_BOTH_REPRESENTATIONS',selected_gain=observed,rank=(1+int((w>=observed).sum()))/100,worlds=99));write('validation/joint-replication-verdicts.csv',pd.DataFrame(jointver))
 v=pd.DataFrame(ver);write('validation/verdicts.csv',v);write('validation/ranks.csv',pd.DataFrame(ranks));write('comparison/conditional-vs-all-static.csv',pd.DataFrame(contrasts));passing=v[v.all_gates_pass];selected=passing.sort_values('gain',ascending=False).iloc[0].to_dict() if len(passing) else None
 save('candidate.json',dict(utc=now(),status='RETROSPECTIVE_MARGINAL_CANDIDATE_ONLY' if selected else 'NO_CANDIDATE_QUALIFIES',selected=selected,code_hashes={p.name:sha(p) for p in (ROOT/'research/nifty_forecast_v32').glob('*.py')},registration_sha256=sha(OUT/'registration.json'),scope='Frozen2025-Nov17, nooperationalissuance; previoushistoryexposed; marginalqualificationdoesnotqualifyjointpaths'))
 if selected:target('PROSPECTIVE_PROTOCOL.md').write_text('Record the frozen marginal law, code/configuration/source receipts and exact C target sessions before outcomes. Score matured outcomes only against all eligible protected/static parents. No issuance is authorized by this protocol. December2026 is insufficient for convincing independent monthly evidence; no2027 targets are authorized.\n',encoding='utf-8')
 print('V32verdicts',len(v),'passes',len(passing),flush=True)
if __name__=='__main__':main()
