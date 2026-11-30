"""Metadata-only conversion of our own date vectors to portable Unicode."""
from .forensic_common import *
def main():
    rows=[]
    for arm in ['zero_location_joint_GJR','independent_state_innovations']:
        p=OUT/f'ablations/joint-{arm}.npz';before=sha(p)
        # Trusted archive created by this run; only its date object metadata
        # requires pickle. Future/current artifacts are pickle-free.
        with np.load(p,allow_pickle=True) as z:days=z['days'].astype('U10');paths=z['ohlc_log_relative']
        numeric=hashlib.sha256(paths.tobytes()).hexdigest();np.savez_compressed(p,days=days,ohlc_log_relative=paths)
        with np.load(p,allow_pickle=False) as z:assert z['days'].dtype.kind=='U' and hashlib.sha256(z['ohlc_log_relative'].tobytes()).hexdigest()==numeric
        rows.append(dict(file=str(p.relative_to(OUT)),before_sha256=before,after_sha256=sha(p),numeric_OHLC_sha256=numeric,date_dtype='U10',numeric_support_unchanged=True))
    save('ablations/date-metadata-amendment.json',dict(recorded_at_utc=now(),failure='Date vector inherited pandas object dtype, requiring pickle despite validnumericOHLC. Discovered by standardallow_pickle=False verification.',repair='Date-onlymetadata conversiontoexplicitUnicodeU10;everyOHLCbyteunchanged;allnewarchivesreadwithallow_pickle=False.',files=rows))
    print('Two forensic datevectors repaired;allnumericOHLCbytesunchanged.',flush=True)
if __name__=='__main__':main()
