"""Remove redundant premarket D2 alias from D4 output scope; no forecast re-estimation."""
from .common import *
def main():
    f=read(OUT/'scenarios/scores.csv.gz');mask=~f.clock.isin(INTRA)&f.target.eq('remaining');write('audit/removed-premarket-D2-alias.csv.gz',f[mask]);write('scenarios/scores.csv.gz',f[~mask]);idx=read(OUT/'scenarios/index.csv');pre=idx[~idx.clock.isin(INTRA)].law.to_numpy(int);path=OUT/'scenarios/laws.npz';before=sha(path)
    with np.load(path) as z:a=z['atoms'].copy();cols=z['columns'].copy()
    j=cols.tolist().index('remaining');a[pre,:,j]=np.nan;np.savez_compressed(target('scenarios/laws.npz'),atoms=a,columns=cols)
    rr=json.loads((OUT/'scenarios/receipt.json').read_text());rr['scores']=int((~mask).sum());rr['premarket_D4']='Unavailable: unknown open is integrated in D2, not mislabeled as a knownmark D4';save('scenarios/receipt.json',rr)
    s=read(OUT/'audit/scenario-resolution.csv');bad=~s.clock.isin(INTRA)&s.target.eq('remaining');write('audit/removed-premarket-resolution-alias.csv',s[bad]);write('audit/scenario-resolution.csv',s[~bad]);er=json.loads((OUT/'examples/receipt.json').read_text());er['resolution_cases']=int((~bad).sum());save('examples/receipt.json',er)
    save('audit/D4-target-scope.json',dict(utc=now(),old_law_sha256=before,new_law_sha256=sha(path),removed_redundant_score_rows=int(mask.sum()),reason='At premarket remaining was a duplicate regular-session component alias, not a D4 knownmark forecast. Retain D2; set premarket D4unavailable.',all_other_joint_atoms_and_primary_forecasts_unchanged=True,example_direction_remaining_was_already_null=True));print('Premarket D2 alias removed from D4 scope',int(mask.sum()),flush=True)
if __name__=='__main__':main()
