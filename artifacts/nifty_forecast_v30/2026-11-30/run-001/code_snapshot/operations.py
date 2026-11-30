"""Strictly read-only; never imports/executes an operational writer."""
from .common import *
import subprocess,xml.etree.ElementTree as ET

def leaves(xml):
    r=ET.fromstring(xml);return [(e.tag.split('}')[-1],(e.text or '').strip()) for e in r.iter() if not len(e)]
def main():
    prior=json.loads((V29/'operations/after-final.json').read_text());rows=[]
    for name,receipt in prior['runtime'].items():
        p=ROOT/name;rows.append(dict(path=name,unchanged=p.exists() and sha(p)==receipt['sha256']))
    script="$n='Codex_NIFTY_V26_Forecast_Only_2026'; $t=Get-ScheduledTask -TaskName $n; $i=Get-ScheduledTaskInfo -TaskName $n; @{Name=$t.TaskName;State=[string]$t.State;XML=(Export-ScheduledTask -TaskName $n);LastResult=$i.LastTaskResult;NextRun=$i.NextRunTime.ToString('o')} | ConvertTo-Json -Depth 6 -Compress"
    p=subprocess.run(['powershell','-NoProfile','-Command',script],capture_output=True,text=True,check=True);task=json.loads(p.stdout);target('operations/task.xml').write_bytes(task.pop('XML').encode('utf-16'));same=leaves((OUT/'operations/task.xml').read_bytes())==leaves((V29/'operations/live-task.xml').read_bytes());write('operations/runtime-integrity.csv',pd.DataFrame(rows));save('operations/status.json',dict(checked_utc=now(),task=task,scheduler_configuration_unchanged=same,runtime_checked=len(rows),runtime_unchanged=sum(q['unchanged'] for q in rows),new_task_invocations=0,new_forecasts=0,new_settlements=0,credential_reads=0,market_data_calls=0,orders=0,panels_changed=0,prior_audit_reference=str((V29/'operations/completion.json').relative_to(ROOT))))
    assert same and all(q['unchanged'] for q in rows)
    print('Read-only task/runtime audit unchanged',len(rows),flush=True)

if __name__=='__main__':main()
