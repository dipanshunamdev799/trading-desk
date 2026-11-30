"""Install/read back the explicitly authorized bounded local forecast-only task."""
import argparse,json,subprocess,sys,xml.etree.ElementTree as ET
from pathlib import Path
from .forecast_bootstrap import ROOT,OPS,sha,emit,now

NAME='Codex_NIFTY_V26_Forecast_Only_2026'

def install():
    home=OPS/'scheduler';home.mkdir(parents=True,exist_ok=True)
    pythonw=Path(sys.executable).with_name('pythonw.exe')
    if not pythonw.is_file():raise RuntimeError('Hidden-windowpythonw.exeisnotinstalled')
    def q(value):return "'"+str(value).replace("'","''")+"'"
    script=f'''$ErrorActionPreference='Stop'
$name={q(NAME)}
$action=New-ScheduledTaskAction -Execute {q(pythonw)} -Argument '-X utf8 -W ignore -m research.nifty_forecast_v26.forecast_daemon scheduled' -WorkingDirectory {q(ROOT)}
$morning=New-ScheduledTaskTrigger -Daily -At '08:15'
$morning.StartBoundary='2026-11-27T08:15:00+05:30'
$morning.EndBoundary='2026-12-31T23:59:59+05:30'
$evening=New-ScheduledTaskTrigger -Daily -At '18:05'
$evening.StartBoundary='2026-11-26T18:05:00+05:30'
$evening.EndBoundary='2026-12-31T23:59:59+05:30'
$principal=New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 90) -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$existing=Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
if ($existing) {{
    if ($existing.Description -notlike '*V26 forecast-only research*' -or $existing.Actions[0].Execute -ne {q(pythonw)} -or $existing.Actions[0].Arguments -ne $action.Arguments) {{ throw 'Existingtaskidentitydiffers;refusingtooverwrite' }}
}} else {{
    Register-ScheduledTask -TaskName $name -Action $action -Trigger @($morning,$evening) -Settings $settings -Principal $principal -Description 'V26 forecast-only research: bounded2026, real-clock native issuance and authoritative post18:00 settlement; no broker orders; no statistical research dependency.' | Out-Null
}}
Export-ScheduledTask -TaskName $name | Set-Content -LiteralPath {q(home/'registered-task.xml')} -Encoding Unicode
Get-ScheduledTaskInfo -TaskName $name | Select-Object LastRunTime,LastTaskResult,NextRunTime,NumberOfMissedRuns | ConvertTo-Json | Set-Content -LiteralPath {q(home/'task-info.json')} -Encoding UTF8
'''
    path=home/'register-task.ps1';path.write_text(script,encoding='utf-8-sig')
    result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',str(path)],capture_output=True,text=True)
    if result.returncode:
        emit(home/'receipt.json',dict(state='BLOCKED BY DATA',attempted_at_utc=now(),reason='WindowsTaskSchedulerregistrationfailed',exit_code=result.returncode,detail=result.stderr[-3000:],manual_command='python -m research.nifty_forecast_v26.forecast_daemon scheduled',orders=0));return False
    xml=(home/'registered-task.xml').read_text(encoding='utf-16');root=ET.fromstring(xml);ns={'t':'http://schemas.microsoft.com/windows/2004/02/mit/task'}
    starts=[x.text for x in root.findall('.//t:StartBoundary',ns)];ends=[x.text for x in root.findall('.//t:EndBoundary',ns)]
    exe=root.find('.//t:Exec/t:Command',ns).text;args=root.find('.//t:Exec/t:Arguments',ns).text
    assert exe.lower()==str(pythonw).lower() and args=='-X utf8 -W ignore -m research.nifty_forecast_v26.forecast_daemon scheduled'
    assert set(starts)=={'2026-11-27T08:15:00+05:30','2026-11-26T18:05:00+05:30'} and set(ends)=={'2026-12-31T23:59:59+05:30'}
    assert root.find('.//t:LogonType',ns).text=='InteractiveToken'
    level=root.find('.//t:RunLevel',ns);assert level is None or level.text=='LeastPrivilege' # omitted is the schema's LeastPrivilege default
    assert root.find('.//t:StartWhenAvailable',ns) is None or root.find('.//t:StartWhenAvailable',ns).text=='false'
    emit(home/'receipt.json',dict(state='VERIFIED',configured_at_utc=now(),task_name=NAME,task_xml_sha256=sha(home/'registered-task.xml'),command=exe,arguments=args,triggers=starts,end_boundaries=ends,execution='Hiddenpythonw;interactiveuser/leastprivilege;nostoredpassword;90minlimit;IgnoreNewmultipleinstances;nocatchupStartWhenAvailable.',conditions='Computerawake,userloggedin,networkandcredentialavailable. Registration/readbackdoesnotguaranteefutureexecutionorsuccessfulissuance. Allactualclock/source/calendar/model/targetguardsrunagain.',scheduler_choice='Codexautomation_updatetoolwasdiscoveredanditslocalscheduledpromptcapabilityinspected. Theuserspecificallyauthorizedadedicatedlocalforecasttask;WindowsTaskSchedulerlaunchesthedeterministicforecast-onlyexecutabledirectlywithoutrequiringamodelprompttowakeupatthe09:10cutoff.',orders=0))
    return True

if __name__=='__main__':print('Scheduledtaskverified' if install() else 'Schedulingblocked;seereceipt')
