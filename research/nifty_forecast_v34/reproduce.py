"""Rebuild offline research into a NEW workspace artifact directory, preserving the sealed original."""
import os,sys
from pathlib import Path

def main():
    if len(sys.argv)!=2:raise SystemExit('Usage: python -m research.nifty_forecast_v34.reproduce artifacts/nifty_forecast_v34/reproduction-001')
    from . import common
    original=common.OUT.resolve();dest=Path(sys.argv[1]).resolve();workspace=common.ROOT.resolve()
    if dest.exists() or not dest.is_relative_to(workspace/'artifacts/nifty_forecast_v34') or dest==original or original.is_relative_to(dest):raise SystemExit('Choose a new directory beneath artifacts/nifty_forecast_v34, separate from the sealed original.')
    common.OUT=dest
    from . import protocol,data,engine,decomposition,daily_nulls,scoring,secondary,supplements,additional,barriers,paths,parents,replays,validation,evidence,tables,figures,reports,seal
    # Source data stay frozen; no acquisition, credentials, operations or scheduler code is invoked.
    protocol.main();data.build();engine.development();engine.run([0]);decomposition.track();daily_nulls.run();scoring.simple();scoring.actual();secondary.classifications();secondary.controls();supplements.structural();supplements.daily_risk();additional.run();barriers.run();paths.run();replays.main();validation.check()
    for start in range(0,100,25):engine.run(list(range(start,start+25)))
    parents.run();evidence.nulls();evidence.daily();evidence.paired();tables.run();figures.run();seal.metadata();reports.run(write_root=False);seal.seal()
    print('Independent destination rebuild complete:',dest)

if __name__=='__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1');main()
