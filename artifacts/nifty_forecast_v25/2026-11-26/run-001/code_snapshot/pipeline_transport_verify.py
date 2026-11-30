"""Exercise binding of an actual prepared current law to immutable transport."""
from .pipeline import *

def main():
    ctx=Decision.make('2026-11-26');path=stage(ctx);s=json.loads(path.read_text());tests=[]
    validate_snapshot(s,allow_late_reconstruction=True)
    tests.append(dict(test='Actual complete current laws,source bodies,code,fits,calendar andtarget identities bind to one frozen preparation',passed=True,laws=len(s['forecasts']),sources=len(s['sources'])))
    def rejected(name,mutator,expected):
        x=copy.deepcopy(s);mutator(x)
        try:validate_snapshot(x,allow_late_reconstruction=True)
        except PipelineFailure as e:assert e.state==expected,(e.state,expected);tests.append(dict(test=name,passed=True,returned_state=e.state))
        else:raise AssertionError(name+' accepted')
    rejected('Stale reference is rejected',lambda x:x.update(completed_session='2026-11-23'),'BLOCKED BY CALENDAR')
    rejected('Wrong target calendar rejected',lambda x:x['forecasts'][0]['target_sessions'].__setitem__(0,'2026-11-24'),'BLOCKED BY CALENDAR')
    rejected('Source arrival edits cannot replace real receipt clocks',lambda x:x['sources'][0].update(received_at_utc='2026-11-26T00:00:00+00:00'),'BLOCKED BY DATA')
    rejected('Forecast fromanother preparation rejected',lambda x:x['forecasts'][0].update(preparation_sha256='0'*64),'BLOCKED BY DATA')
    rejected('Changed modelcode rejected',lambda x:x['forecasts'][0].update(model_source_sha256='0'*64),'BLOCKED BY REPLAY')
    rejected('Unmatured fittedlabel rejected',lambda x:x['forecasts'][0]['fitted_states'][0].update(latest_label_maturity='2026-11-26T18:00:00+05:30'),'BLOCKED BY REPLAY')
    rejected('Absent historical replay rejected',lambda x:x['forecasts'][0].pop('replay'),'BLOCKED BY REPLAY')
    # Even a genuine-classification edit of a late snapshot cannot issue: the
    # source bound remains after08:55 and actualtime is checked independently.
    try:issue(path)
    except PipelineFailure as e:assert e.state in ['MISSED CUTOFF','BLOCKED BY DATA'];tests.append(dict(test='Real current late snapshot cannot issue',passed=True,returned_state=e.state))
    else:raise AssertionError('Late snapshotissued')
    emit(OUT/'pipeline/verification/transport-checks.json',dict(checked_at_utc=now(),state='VERIFIED',passed=len(tests),failed=0,snapshot=fingerprint(path),tests=tests,new_issues=0))
    print('VERIFIED',len(tests),'full-preparation/transportchecks;',len(s['forecasts']),'laws remain unissued',flush=True)

if __name__=='__main__':main()
