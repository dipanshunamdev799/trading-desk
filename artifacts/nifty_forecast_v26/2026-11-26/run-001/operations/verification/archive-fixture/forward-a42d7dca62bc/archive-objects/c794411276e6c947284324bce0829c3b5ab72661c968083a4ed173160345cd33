"""Exact V22 monthly foreign-tail handoff from verified current donor state."""
from .native_core import *
from research.nifty_forecast_v22.analogues import weighted_quantile
from research.nifty_forecast_v20.modeling import blend_laws

def finalize(ctx,parent,recipe):
    if recipe.get('state')!='VERIFIED' or recipe.get('decision')!=ctx.day:raise PipelineFailure('BLOCKED BY REPLAY','Exact current foreign-nearest donor state not verified for this decision')
    log=np.log1p(np.asarray(recipe['mapped_terminal'],float));weights=np.asarray(recipe['weights'],float)
    if int(recipe['latest_mature_ns'])>=pd.Timestamp(ctx.information_cutoff).tz_convert('UTC').value:raise PipelineFailure('BLOCKED BY DATA','Foreign donor target has not matured before native snapshot')
    lo,hi=weighted_quantile(log,weights,[.1,.9]);use=(log<=lo)|(log>=hi);log=log[use];weights=weights[use];weights=weights/weights.sum()
    tails=np.expm1(log-weights@log+parent.weights@np.log1p(parent.atoms))
    atoms,mass=blend_laws(parent.atoms,parent.weights,tails,weights,.12);law=Law.build(atoms,mass)
    home=OUT/f'pipeline/preparations/{ctx.day}/foreign-tail';home.mkdir(parents=True,exist_ok=True)
    exact_law_store(home/'law.npz',[law])
    receipt=dict(state='VERIFIED',generated_at_utc=now(),decision=ctx.__dict__,classification='late current-data reconstruction; not a genuine issue',model='V22 foreign-tail mixture',horizon=21,
        original_parent='anchor_aggregate_position',parent_p=parent.positive(),tail_members=int(use.sum()),original_donor_members=len(use),tail_share=.12,quantile10_log=float(lo),quantile90_log=float(hi),
        donor_receipt=dict(file=str((OUT/f'pipeline/weekly/foreign/{ctx.day}/receipt.json').relative_to(ROOT)),sha256=sha(OUT/f'pipeline/weekly/foreign/{ctx.day}/receipt.json')),
        p=law.positive(),mean=law.moments()[0],variance=law.moments()[1],latest_donor_maturity=pd.Timestamp(recipe['latest_mature_ns'],tz='UTC').isoformat(),new_issues=0,orders=0)
    emit(home/'receipt.json',receipt);return law,receipt

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--decision-date',required=True);a=p.parse_args();ctx=Decision.make(a.decision_date)
    home=OUT/f'pipeline/preparations/{ctx.day}/position';index=read(str((home/'law-index.json').relative_to(OUT)))
    i=next(r['law'] for r in index['laws'] if r['model']=='anchor_aggregate_position')
    with np.load(home/'corrected-laws.npz') as z:parent=Law(z['atoms'][z['offsets'][i]:z['offsets'][i+1]],z['weights'][z['offsets'][i]:z['offsets'][i+1]])
    law,r=finalize(ctx,parent,read(f'pipeline/weekly/foreign/{ctx.day}/receipt.json'))
    print('VERIFIED exact current foreign-tail handoff; p=',law.positive(),';0issues',flush=True)
