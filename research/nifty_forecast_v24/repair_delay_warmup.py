"""One recorded implementation repair; preserve the superseded ten cases."""
from .common import *
from .laws import load,Law,store

def main():
    receipt=OUT/'delay-warmup-amendment.json'
    if receipt.exists():raise RuntimeError('Completed amendment preserved')
    f=pd.read_csv(OUT/'probability-cases.csv.gz');a,w,o=load('probability-laws.npz')
    old=[];prior_laws=[];repairs=[]
    save('delay-warmup-amendment.json',dict(recorded_before_repair_utc=now(),
        reason='Review found that the nominal five-issue delay control clamped negative indices to the first known issue. Its first five predictions therefore applied a correction despite active=false. Correct those ten total warm-up cases to the intended unchanged-parent fallback. This affects no fitted state, main candidate, path weight or other model.',
        changed_model='delayed_shape_correction',cases=10,status='repair begun; prior full laws retained separately'))
    for h in HORIZONS:
        parent=f[f.horizon.eq(h)&f.model.eq('parent')].sort_values('day').iloc[:5]
        delayed=f[f.horizon.eq(h)&f.model.eq('delayed_shape_correction')].set_index('day')
        for p in parent.itertuples():
            row=delayed.loc[p.day];j=int(row.law);old.append(row.to_dict()|dict(day=p.day))
            lo,hi=o[j:j+2];prior_laws.append(Law(a[lo:hi].copy(),w[lo:hi].copy()))
            l0,l1=o[int(p.law):int(p.law)+2]
            assert hi-lo==l1-l0
            a[lo:hi]=a[l0:l1];w[lo:hi]=w[l0:l1]
            ids=f.index[f.law.eq(j)];assert len(ids)==1
            scores=f.columns[f.columns.get_loc('actual'):]
            f.loc[ids[0],scores]=f.loc[p.Index,scores]
            f.loc[ids[0],'construction']='unchanged fallback: fewer than five earlier issue dates'
            repairs.append(dict(horizon=h,day=p.day,old_probability=float(row.p),new_probability=float(p.p),law=j))
    write('delay-warmup-superseded-cases.csv',pd.DataFrame(old));store('delay-warmup-superseded-laws.npz',prior_laws)
    write('probability-cases.csv.gz',f)
    np.savez_compressed(OUT/'probability-laws.npz',atoms=a,weights=w,offsets=o)
    save('delay-warmup-amendment.json',dict(recorded_at_utc=now(),reason='First five dates of a five-issue delay have no eligible five-date-old correction; unchanged parent is required.',
        changed_cases=repairs,number_changed=len(repairs),superseded_complete_laws='delay-warmup-superseded-laws.npz',
        all_other_fits_and_laws='Unchanged; refit/reselection null and path studies do not use this control.',retrospective_only=True,status='completed'))
    print('Repaired ten delayed-control warm-up cases; preserved prior laws and scores.',flush=True)

if __name__=='__main__':main()
