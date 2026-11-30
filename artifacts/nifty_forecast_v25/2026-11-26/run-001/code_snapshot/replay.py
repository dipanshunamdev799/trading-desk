"""Replay statistical stages in a new V25 directory without changing the sealed run."""
import argparse,importlib,shutil,json
from pathlib import Path
from . import common

STAGES=['reproduce','prior_forensics','synthetic','database','models','generate','diagnostics','precision','evidence','gap_controls','contributions','risk_references','secondary_controls','supplemental_evidence','falsification','figures','report']

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True,help='New directory under artifacts/nifty_forecast_v25, outside the sealed source run.')
    parser.add_argument('--stage',choices=STAGES,action='append',required=True,help='Run in the specified order; may be repeated. Prerequisite outputs must already exist in the replay directory.')
    parser.add_argument('--resume',action='store_true',help='Explicitly continue an existing replay directory created by this command.')
    args=parser.parse_args();source=common.OUT.resolve();dest=args.output.resolve();allowed=(common.ROOT/'artifacts/nifty_forecast_v25').resolve()
    if not dest.is_relative_to(allowed) or dest==allowed or dest==source or dest.is_relative_to(source) or source.is_relative_to(dest):raise ValueError('Replay output must be a separate new V25 run, never a predecessor or the sealed run.')
    receipt=dest/'replay-execution.json'
    if dest.exists() and any(dest.iterdir()) and not(args.resume and receipt.exists()):raise FileExistsError('Nonempty output is not a recognized explicitly resumed replay.')
    dest.mkdir(parents=True,exist_ok=True)
    if receipt.exists():log=json.loads(receipt.read_text())
    else:
        log=dict(created_at_utc=common.now(),source_run=str(source),source_registration_sha256=common.sha(source/'registration.json'),meaning='Reproduction of an exposed registered experiment; this is not a newly preregistered or independently validated study.',stages=[])
        for name in ['registration.json','MISSION.md']:shutil.copy2(source/name,dest/name)
    common.OUT=dest
    for stage in args.stage:
        module=importlib.import_module('research.nifty_forecast_v25.'+stage)
        assert module.OUT.resolve()==dest,'Stage captured a different output root'
        started=common.now();(module.build if stage=='database' else module.main)();log['stages'].append(dict(stage=stage,started_at_utc=started,completed_at_utc=common.now(),source_sha256=common.sha(Path(module.__file__))))
        receipt.write_text(json.dumps(log,indent=2),encoding='utf-8')
        print('Replay stage completed:',stage,flush=True)

if __name__=='__main__':main()
