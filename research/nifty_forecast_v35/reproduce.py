"""Replay V35 into a fresh local archive while preserving sealed predecessors."""
import argparse,os,subprocess,sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--dry-run',action='store_true');args=p.parse_args();root=Path(__file__).resolve().parents[2];out=(root/args.output).resolve();assert out.is_relative_to(root) and out!=root,'Use a fresh research directory inside the repository';assert not out.exists(),'Refusing existing output directory';stages=[('protocol',[]),('data',[]),('parents',[]),('engine',['development']),('timing',['development']),('engine',['actual'])]
    chunks=[(0,50),(50,100),(100,150),(150,200)]
    stages += [('engine',[str(a),str(b)]) for a,b in chunks];stages += [('timing',['actual'])]+[('timing',[str(a),str(b)]) for a,b in chunks];stages += [('curves',[]),('secondary',[]),('applications',[]),('full_sessions',[]),('options',[]),('strict_barriers',[]),('augment',[]),('risk_nulls',['prepare'])]+[('risk_nulls',[str(a),str(b)]) for a,b in chunks]+[('evaluate',['worlds']),('evaluate',['events']),('summaries',[]),('bands',[]),('enrichment',[]),('validation',[]),('validation',['custody']),('knowledge',[]),('figures',[]),('reports',[]),('seal',[])]
    env=os.environ.copy();env.update(NIFTY_V35_OUTPUT=str(out),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    print('V35 output:',out,flush=True)
    for name,argv in stages:
      cmd=[sys.executable,'-X','utf8','-W','ignore','-m','research.nifty_forecast_v35.'+name]+argv;print(' '.join(cmd),flush=True)
      if not args.dry_run:subprocess.run(cmd,cwd=root,env=env,check=True)
    if not args.dry_run:print('Completed separate sealed V35 reproduction',out,flush=True)

if __name__=='__main__':main()
