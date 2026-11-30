from .common import *

def main():
    p=OUT/'database/clock-snapshots.csv.gz';f=read_csv(p);m=read_csv(OUT/'database/daily.csv',index_col=0);z=np.load(V26/'database/intraday-minute-quotes.npz');days=z['days'];eligible=z['eligible']&~z['conflicting'];closes=z['close_utc_ns'];before=f[['known_move','gap_z','trend_z','log_rv_ratio','iv','trailing_sigma']].to_numpy(float).copy();backup=target('development/clock-snapshots-before-publication-metadata-audit.csv.gz')
    if not backup.exists():backup.write_bytes(p.read_bytes())
    f['availability_policy_cutoff_ns']=f.decision_ns
    for i,q in f[f.clock.eq('1815')].iterrows():
        ids=(days==q.day)&eligible;f.loc[i,'last_bar_close_ns']=int(closes[ids].max());f.loc[i,'availability_policy_cutoff_ns']=stamp(q.day,'18:00');f.loc[i,'n_bars']=int(ids.sum());f.loc[i,'official_open']=m.open.loc[q.day]
    assert np.array_equal(before,f[['known_move','gap_z','trend_z','log_rv_ratio','iv','trailing_sigma']].to_numpy(float),equal_nan=True);write('database/clock-snapshots.csv.gz',f)
    definitions=[]
    for col in f.columns:
        definitions.append(dict(feature=col,source='V29frozenminute-prefix/asofsnapshot; V25dailyOHLC; V27HF; see sourceinventory',transformation={'log_rv_ratio':'log(prefixRV/past60same-clockmedian); completedclockusesfullsessionvariance, prior60sessionsonly','known_move':'log(clockmark/previousofficialclose)','last_bar_close_ns':'Actualeligibleminute-barcompletionUTCnanoseconds, neverpublicationtime','availability_policy_cutoff_ns':'Declaredinformationdeadline; completed18:15clockassumes18:00sourceavailability, notanactualoldvendorreceipt','iv':'Prior/asof08:55EOD-derivedIVproxy, heldintraday; nofreshquote','official_open':'Currentofficialopenonlyafteropen/completedsession; nofuturecloseat15:00'}.get(col,'Exactfrozencolumnortransformationin database.py / predecessorV29featuredefinitions'),availability='Intradaybarclose<=decision-1minute; completedfeaturesassumedavailable18:00for18:15; retrospective reconstruction',bounds='2025-01-01–2026-11-17'))
    write('database/feature-definitions.csv',pd.DataFrame(definitions));save('verification/completion-metadata-audit.json',dict(correction='Initialcompletedclocklast_bar_close_nsheld18:00availabilityassumption. ActualbarendnowrestoredfromrawminuteNPZ;18:00separatedintoavailability_policy_cutoff_ns.',trained_numeric_features_unchanged=True,model_parameters_changed=False,score_probabilities_changed=False,retrospective_not_genuine_issued_snapshots=True))
    print('Publicationpolicyandactualbarcompletionseparated; fittedfeaturesunchanged',flush=True)

if __name__=='__main__':main()
