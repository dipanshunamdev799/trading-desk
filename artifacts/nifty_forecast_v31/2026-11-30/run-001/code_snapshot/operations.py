"""Read-only operational audit; no operational writer imported or invoked."""
from .common import *
from research.nifty_forecast_v30.operations import leaves
import subprocess

def main():
    old=json.loads((V29/'operations/after-final.json').read_text());rows=[]
    for name,receipt in old['runtime'].items():
      p=ROOT/name;rows.append(dict(path=name,unchanged=p.exists() and sha(p)==receipt['sha256']))
    script="$n='Codex_NIFTY_V26_Forecast_Only_2026';$t=Get-ScheduledTask -TaskName $n;$i=Get-ScheduledTaskInfo -TaskName $n;@{Name=$t.TaskName;State=[string]$t.State;XML=(Export-ScheduledTask -TaskName $n);LastResult=$i.LastTaskResult;NextRun=$i.NextRunTime.ToString('o')}|ConvertTo-Json -Depth 6 -Compress"
    p=subprocess.run(['powershell','-NoProfile','-Command',script],capture_output=True,text=True,check=True);task=json.loads(p.stdout);target('operations/task.xml').write_bytes(task.pop('XML').encode('utf-16'));same=leaves((OUT/'operations/task.xml').read_bytes())==leaves((V30/'operations/task.xml').read_bytes());write('operations/runtime-integrity.csv',pd.DataFrame(rows));save('operations/status.json',dict(checked_utc=now(),task=task,scheduler_configuration_unchanged=same,runtime_checked=len(rows),runtime_unchanged=sum(x['unchanged'] for x in rows),agent_task_invocations=0,agent_forecasts=0,agent_settlements=0,credential_reads=0,market_data_calls=0,orders=0))
    assert same and all(x['unchanged'] for x in rows);print('Read-only task/runtime unchanged',len(rows),flush=True)

if __name__=='__main__':main()
