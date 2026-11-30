"""Explicit isolated statistical replay; never schedules or issues forecasts."""
import argparse,importlib,shutil
from pathlib import Path
from . import common
STAGES=['database','forensics','ablations','uncertainty','generate','events','initial_recovery','stack','scheduled','transitions','transition_factorial','canonical_transitions','falsification','forensic_dates','forensic_labels','forensic_verify','transition_verify','reviewer','intraday_geometry','evidence','comparison','figures','reports']
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--stage',choices=STAGES,action='append',required=True);p.add_argument('--resume',action='store_true');a=p.parse_args()
    source=common.OUT.resolve();dest=a.output.resolve();allowed=(common.ROOT/'artifacts/nifty_forecast_v26').resolve()
    if not dest.is_relative_to(allowed) or dest==allowed or dest==source or dest.is_relative_to(source) or source.is_relative_to(dest) or any(x.casefold()=='forward_runtime' for x in dest.parts):raise ValueError('Replay requires a separate new V26 research directory, never sealed/current/runtime/predecessor paths')
    receipt=dest/'replay-execution.json'
    if dest.exists() and any(dest.iterdir()) and not(a.resume and receipt.exists()):raise FileExistsError('Nonempty output is not a recognized explicitly resumed replay')
    dest.mkdir(parents=True,exist_ok=True)
    if receipt.exists():
        import json
        log=json.loads(receipt.read_text())
    else:
        log=dict(recorded_at_utc=common.now(),source_run=str(source),source_registration_sha256=common.sha(source/'registration.json'),meaning='Reproduction of an exposed registered study, not a new independent/preregistered market experiment.',stages=[])
        for name in ['MISSION.md','registration.json']:shutil.copy2(source/name,dest/name)
        raw=source/'database/intraday-sources'
        if raw.exists():shutil.copytree(raw,dest/'database/intraday-sources',dirs_exist_ok=False)
    common.OUT=dest
    common.save('replay-execution.json',log)
    for stage in a.stage:
        m=importlib.import_module('research.nifty_forecast_v26.'+stage);assert m.OUT.resolve()==dest,(stage,m.OUT)
        start=common.now();m.main();log['stages'].append(dict(stage=stage,start=start,completed=common.now(),source_sha256=common.sha(Path(m.__file__))))
        common.save('replay-execution.json',log);print('Replayed',stage,flush=True)
if __name__=='__main__':main()
