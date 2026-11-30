"""Separate two forensic diagnostic names from bounded main geometry metrics."""
from .forensic_common import *

def main():
    changes=[]
    replacements={'overnight_variance_share':'overnight_total_variance_ratio','excursion_imbalance':'range_midpoint_relative_to_origin'}
    for folder in ['reproduction','ablations','uncertainty']:
        for p in sorted((OUT/folder).glob('*.csv*')):
            f=pd.read_csv(p,float_precision='round_trip',keep_default_na=False,na_values=['']);mapping={}
            for column in f:
                for old,new in replacements.items():
                    if column.startswith(old):mapping[column]=new+column[len(old):]
            if not mapping:continue
            before=sha(p);renamed=f.rename(columns=mapping);renamed.to_csv(p,index=False)
            checked=pd.read_csv(p,float_precision='round_trip',keep_default_na=False,na_values=['']);pd.testing.assert_frame_equal(renamed,checked,check_dtype=False)
            changes.append(dict(file=str(p.relative_to(OUT)),columns=mapping,before_sha256=before,after_sha256=sha(p),numerical_values_identical=True))
    save('reproduction/diagnostic-label-amendment.json',dict(recorded_at_utc=now(),meaning='Label-only separation of two diagnostics from main bounded geometry names. No forecast/path/law/probability or numeric score changed.',definitions={'overnight_total_variance_ratio':'sum(gap²)/sum(total_daily_return²), can exceed1 because overnight/regular cross terms are retained. Not bounded overnight share gap²/(gap²+regular²).','range_midpoint_relative_to_origin':'(highest_log_high+lowest_log_low)/(highest_log_high-lowest_log_low), may exceed[-1,1] if all OHLC lie on one side of origin. Not the origin-anchored bounded excursion imbalance.'},files=changes))
    print('Diagnostic-only labels separated:',len(changes),'CSVfiles;allnumericvalues unchanged.',flush=True)

if __name__=='__main__':main()
