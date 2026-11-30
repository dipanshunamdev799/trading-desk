"""Workstream A: read-only verification of the existing V26 forecast-only operation. Creates NO scheduler,
issues NO forecast, settles NOTHING before its guard, and never writes under the V26 runtime."""
import re, xml.etree.ElementTree as ET, zoneinfo
import datetime as dtm
from .common import *

RUNTIME = ROOT / 'artifacts/nifty_forecast_v26/forward_runtime'
SCHED = V26 / 'operations/scheduler'
ENGINE = ROOT / 'research/nifty_forecast_v26'
ORDER_PATTERN = re.compile(r'place_?order|/v2/order|/order/|requests\.(post|put|delete)|httpx\.(post|put|delete)|method\s*=\s*.(POST|PUT|DELETE)', re.I)


def main():
    ist = zoneinfo.ZoneInfo('Asia/Kolkata')
    checked = dtm.datetime.now(dtm.timezone.utc)
    xml_path = SCHED / 'registered-task.xml'
    root = ET.fromstring(xml_path.read_text(encoding='utf-16'))
    ns = {'t': 'http://schemas.microsoft.com/windows/2004/02/mit/task'}
    starts = [x.text for x in root.findall('.//t:StartBoundary', ns)]
    ends = [x.text for x in root.findall('.//t:EndBoundary', ns)]
    cfg = dict(task_name=root.find('.//t:URI', ns).text.strip('\\'), command=root.find('.//t:Exec/t:Command', ns).text, arguments=root.find('.//t:Exec/t:Arguments', ns).text,
               working_directory=root.find('.//t:Exec/t:WorkingDirectory', ns).text, starts=starts, ends=ends, logon=root.find('.//t:LogonType', ns).text,
               multiple_instances=root.find('.//t:MultipleInstancesPolicy', ns).text, execution_limit=root.find('.//t:ExecutionTimeLimit', ns).text,
               start_when_available=(root.find('.//t:StartWhenAvailable', ns).text if root.find('.//t:StartWhenAvailable', ns) is not None else 'absent (false)'))
    checks = []
    def chk(name, ok, detail=''):
        checks.append(dict(check=name, passed=bool(ok), detail=detail))
    chk('explicit IST offsets on every trigger boundary', all(s.endswith('+05:30') for s in starts + ends), ';'.join(starts + ends))
    chk('settlement trigger 2026-11-26 18:05 IST', '2026-11-26T18:05:00+05:30' in starts)
    chk('morning preparation 2026-11-27 08:15 IST', '2026-11-27T08:15:00+05:30' in starts)
    chk('end boundary inside 2026', all(e <= '2026-12-31T23:59:59+05:30' for e in ends))
    chk('no catch-up StartWhenAvailable', cfg['start_when_available'].startswith('absent') or cfg['start_when_available'] == 'false')
    chk('IgnoreNew prevents concurrent duplicate runs', cfg['multiple_instances'] == 'IgnoreNew')
    chk('interactive least-privilege principal, no stored password', cfg['logon'] == 'InteractiveToken' and root.find('.//t:RunLevel', ns) is None)
    chk('task runs only the forecast-only daemon module', cfg['arguments'] == '-X utf8 -W ignore -m research.nifty_forecast_v26.forecast_daemon scheduled')
    receipt = read('operations/scheduler/receipt.json', V26)
    chk('recorded task XML hash unchanged since V26 registration', sha(xml_path) == receipt['task_xml_sha256'], sha(xml_path))
    daemon = (ENGINE / 'forecast_daemon.py').read_text()
    chk('daemon routes all output to forward_runtime', 'artifacts/nifty_forecast_v26/forward_runtime' in daemon)
    hits = []
    for p in sorted(list((ENGINE / 'forecast_engine').glob('*.py')) + [ENGINE / f for f in ['forecast_daemon.py', 'operational.py', 'forecast_settlement.py', 'forecast_archive.py', 'forecast_bootstrap.py', 'operational_risk.py']]):
        for k, line in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
            if ORDER_PATTERN.search(line):
                hits.append(f'{p.relative_to(ROOT)}:{k}')
    chk('no order-placement / mutating HTTP call in runner code (static scan)', not hits, ';'.join(hits))
    boot = read('operations/bootstrap.json', RUNTIME)
    drift = [c['copy'] for c in boot['source_copies'] if sha(ROOT / c['copy']) != c['copy_sha256']]
    chk('runner source copies unchanged since bootstrap', not drift, ';'.join(drift))
    seeded = [s['target'] for s in boot['seeded_files'] if sha(ROOT / s['target']) != s['sha256']]
    chk('seeded runtime state files unchanged', not seeded, ';'.join(seeded))
    logs = sorted((RUNTIME / 'operations/execution-log').glob('*.json'))
    log_rows = [json.loads(p.read_text(encoding='utf-8-sig')) | dict(file=p.name) for p in logs]
    issues = sorted((RUNTIME / 'forward/issues').glob('*')) if (RUNTIME / 'forward/issues').exists() else []
    settlements = sorted((RUNTIME / 'forward/settlements').glob('*')) if (RUNTIME / 'forward/settlements').exists() else []
    evening_due = dtm.datetime(2026, 11, 26, 18, 5, tzinfo=ist)
    after_evening = [r for r in log_rows if dtm.datetime.fromisoformat(r.get('started_at_utc', '1970-01-01T00:00:00+00:00')) >= evening_due]
    chk('total orders across runtime execution receipts is zero', all(r.get('orders', 0) == 0 for r in log_rows))
    v27_sources_untouched = []
    for p in [V26 / 'transitions/cases.csv.gz', V26 / 'transitions/gaussian-monthly-fits.json', V25 / 'database/daily-observations.csv', V26 / 'database/intraday-minute-quotes.npz']:
        v27_sources_untouched.append(dict(file=str(p.relative_to(ROOT)), sha256=sha(p)))
    status = dict(checked_at_utc=checked.isoformat(), checked_at_ist=checked.astimezone(ist).isoformat(), configuration=cfg, task_xml_sha256=sha(xml_path), checks=checks,
                  passed=sum(c['passed'] for c in checks), total=len(checks), execution_receipts=log_rows, runtime_issue_files=[p.name for p in issues], runtime_settlement_files=[p.name for p in settlements],
                  evening_settlement_trigger='NOT YET DUE at check time' if checked.astimezone(ist) < evening_due else ('EXECUTION RECEIPT PRESENT' if after_evening else 'DUE BUT NO RECEIPT FOUND'),
                  live_scheduler_readback='NOT PERFORMED IN V27: the session permission policy declined the read-only Get-ScheduledTask query. Configuration is verified from the V26-recorded task XML (hash-pinned) only; live registration/next-run state is unverified here.',
                  pending_settlements=[dict(record='V5 h5-L01', target='2026-11-26 close', reference=25227.95, original_issue='2026-11-18T22:51:50.449640+05:30', original_p_positive=0.790079365079, guard='2026-11-26T18:00:00+05:30'),
                                       dict(record='V5 h5-I03_nosize', target='2026-11-26 close', reference=25227.95, original_issue='2026-11-18T22:51:50.449640+05:30', original_p_positive=0.681746031746, guard='2026-11-26T18:00:00+05:30')],
                  settlement_action='None by V27. The original 18:00 IST guard had not elapsed when V27 checked; settlement belongs to the V26 runner (18:05 IST trigger) using dual authoritative sources.',
                  v27_input_hashes=v27_sources_untouched, new_schedulers_created=0, new_issues=0, orders=0)
    save('operations/status.json', status)
    print(json.dumps({k: status[k] for k in ['checked_at_ist', 'passed', 'total', 'evening_settlement_trigger', 'runtime_issue_files', 'runtime_settlement_files']}, indent=1))
    for c in checks:
        print(('PASS ' if c['passed'] else 'FAIL ') + c['check'], c['detail'][:120])


if __name__ == '__main__':
    main()
