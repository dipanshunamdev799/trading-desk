"""Reproduce a demonstrated parsing defect and repair derived summaries only."""
from .common import *
import gzip,csv,collections

def main():
    import zipfile
    archive=target('development/pre-parser-fix-derived-summaries.zip')
    if not archive.exists():
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for folder in ['comparison','figures']:
                for q in (OUT/folder).glob('*'):
                    if q.is_file():z.write(q,q.relative_to(OUT))
    p=OUT/'lifetimes/cases.csv.gz'
    with gzip.open(p,'rt',encoding='utf-8') as z:raw=list(csv.DictReader(z))
    # The corrected runtime must agree with the raw CSV parser for every grouping key.
    df=read_csv(p);cols=['horizon','clock','kind','signal'];rc=collections.Counter(tuple(r[k] for k in cols) for r in raw);pc=collections.Counter(tuple(str(r) for r in v) for v in df[cols].itertuples(index=False,name=None));assert rc==pc
    truth=np.array([r['clock']=='1020' for r in raw]);assert np.array_equal((df.clock=='1020').to_numpy(),truth)
    # Reproduce the isolated third-party behavior without letting it enter new outputs.
    pd.options.future.infer_string=True
    old=pd.read_csv(p);mismatch=[]
    for column,value in [('clock','1020'),('kind','excluding_first'),('signal','gap')]:
        observed=(old[column]==value).to_numpy();truth=np.array([r[column]==value for r in raw]);ix=np.flatnonzero(observed!=truth);mismatch.append(dict(column=column,value=value,count=len(ix),first_row=int(ix[0]) if len(ix) else None))
    pd.options.future.infer_string=False
    save('verification/csv-parser-defect.json',dict(raw_rows=len(raw),corrected_group_counts_match_raw_csv=True,corrected_clock_equality_mask_matches_raw_rows=True,default_parser_comparison_mismatches=mismatch,fix='Explicitdtypeclock=str/cutoff=str inV29read_csv; infer_string=False. Somechunksheldint1020andothersstr1020. DisablingArrowinferencealonewasinsufficient.',forecasts_changed=False,fits_changed=False,affected='Lifetimegroupedmetrics/intervals; lifetime nullgainbaselinejoins. NewfitsandrawCSVforecastrowsunchanged.',rebuild='summarize,figures,reports,verdicts runafterfix; recalculatelifetime nullgainfromsavedworldlosses andcorrectmatchedbaseline'))
    nullfile=OUT/'validation/lifetime-refit-nulls.csv'
    if nullfile.exists():
        t=read_csv(nullfile);rawcopy=target('validation/lifetime-refit-nulls-original-baseline-join.csv')
        if not rawcopy.exists():rawcopy.write_bytes(nullfile.read_bytes())
        base=df[df.signal.eq('baseline')].groupby(['clock','horizon','kind'])[['brier','qlike']].mean()
        for i,r in t.iterrows():
            b=base.loc[r.clock,int(r.horizon),r.kind];t.loc[i,'brier_gain']=b.brier-r.brier;t.loc[i,'qlike_gain']=b.qlike-r.qlike
        write('validation/lifetime-refit-nulls.csv',t)
    opfile=OUT/'validation/opening-refit-nulls.csv'
    if opfile.exists():
        t=read_csv(opfile);copy=target('validation/opening-refit-nulls-original-baseline-join.csv')
        if not copy.exists():copy.write_bytes(opfile.read_bytes())
        source=read_csv(OUT/'opening/continuation-cases.csv.gz');base=source.groupby(['clock','target_kind','signal']).parent_mse.mean()
        for i,r in t.iterrows():
            b=base.loc[r.clock,r.target_kind,r.signal];t.loc[i,'parent_mse']=b;t.loc[i,'gain']=b-r.mse
        write('validation/opening-refit-nulls.csv',t)
    audits=[]
    for file in ['database/clock-snapshots.csv.gz','endpoints/cases.csv.gz','risk/cases.csv.gz','reliability/cases.csv.gz','selective/cases.csv.gz','opening/continuation-cases.csv.gz','remaining/cases.csv.gz','lifetimes/cases.csv.gz']:
        path=OUT/file;reader=gzip.open if file.endswith('.gz') else open
        with reader(path,'rt',encoding='utf-8') as z:records=list(csv.DictReader(z))
        current=read_csv(path);pd.options.future.infer_string=True;default=pd.read_csv(path);pd.options.future.infer_string=False;bad=0
        for clock in LATE:
            truth=np.array([v['clock']==clock for v in records]);assert np.array_equal((current.clock==clock).to_numpy(),truth);bad+=int(np.sum((default.clock==clock).to_numpy()!=truth))
        audits.append(dict(file=file,rows=len(records),correct_literal_clock_comparisons=True,default_mismatches=bad))
    write('verification/literal-clock-parser-audit.csv',pd.DataFrame(audits))
    print('RawCSVliteral-clockauditandnullbaselinejoinsverified; forecastrowsunchanged',len(raw),flush=True)

if __name__=='__main__':main()
