$ErrorActionPreference='Stop'
$name='Codex_NIFTY_V26_Forecast_Only_2026'
$action=New-ScheduledTaskAction -Execute 'C:\Python3\pythonw.exe' -Argument '-X utf8 -W ignore -m research.nifty_forecast_v26.forecast_daemon scheduled' -WorkingDirectory 'C:\Users\dipanshu.namdev\Desktop\my_space\trading-desk'
$morning=New-ScheduledTaskTrigger -Daily -At '08:15'
$morning.StartBoundary='2026-11-27T08:15:00+05:30'
$morning.EndBoundary='2026-12-31T23:59:59+05:30'
$evening=New-ScheduledTaskTrigger -Daily -At '18:05'
$evening.StartBoundary='2026-11-26T18:05:00+05:30'
$evening.EndBoundary='2026-12-31T23:59:59+05:30'
$principal=New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 90) -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$existing=Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
if ($existing) {
    if ($existing.Description -notlike '*V26 forecast-only research*' -or $existing.Actions[0].Execute -ne 'C:\Python3\pythonw.exe' -or $existing.Actions[0].Arguments -ne $action.Arguments) { throw 'Existingtaskidentitydiffers;refusingtooverwrite' }
} else {
    Register-ScheduledTask -TaskName $name -Action $action -Trigger @($morning,$evening) -Settings $settings -Principal $principal -Description 'V26 forecast-only research: bounded2026, real-clock native issuance and authoritative post18:00 settlement; no broker orders; no statistical research dependency.' | Out-Null
}
Export-ScheduledTask -TaskName $name | Set-Content -LiteralPath 'C:\Users\dipanshu.namdev\Desktop\my_space\trading-desk\artifacts\nifty_forecast_v26\2026-11-26\run-001\operations\scheduler\registered-task.xml' -Encoding Unicode
Get-ScheduledTaskInfo -TaskName $name | Select-Object LastRunTime,LastTaskResult,NextRunTime,NumberOfMissedRuns | ConvertTo-Json | Set-Content -LiteralPath 'C:\Users\dipanshu.namdev\Desktop\my_space\trading-desk\artifacts\nifty_forecast_v26\2026-11-26\run-001\operations\scheduler\task-info.json' -Encoding UTF8
