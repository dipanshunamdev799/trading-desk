"""V28 authenticated event calendar, 2025-01-01 .. 2026-12-31 (read-only GETs; every saved document has a receipt).

Families
  rbi_policy          RBI MPC resolutions (rbi.org.in press releases) + Governor's statements for CRR
  fomc_decision       FOMC statements (federalreserve.gov calendar + statement pages), cross-checked with FRED DFEDTARU/L
  us_cpi_first        US CPI first releases re-used by reference from V20 (FRASER PDFs)
  india_cpi / india_gdp   MOSPI release dates (+ first-release headline only when an authentic dated document parses)
  india_union_budget  Union Budget presentation dates (NSE special-session evidence + official page when retrievable)
  us_employment       BLS Employment Situation (optional; recorded as failed when the source blocks automated GETs)
Future events after 2026-11-26 are listed only as scheduled, without outcomes.
"""
from concurrent.futures import ThreadPoolExecutor
import gzip
import re
import time

from bs4 import BeautifulSoup

from .common import *

IST = 'Asia/Kolkata'
ET = 'America/New_York'
RBI_PR = 'https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid={}'
RBI_POLICY_PAGE = 'https://www.rbi.org.in/Scripts/Annualpolicy.aspx'
RBI_SCHEDULES = {'2025-26': 60062, '2026-27': 62422}  # 'Meeting Schedule of the Monetary Policy Committee' press releases
FED_CAL = 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm'
FED = 'https://www.federalreserve.gov'
BLS_EMPSIT = 'https://www.bls.gov/schedule/news_release/empsit.htm'
BUDGET_PAGE = 'https://www.indiabudget.gov.in/'
MONTHS = {m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september',
                                      'october', 'november', 'december'], 1)}
COLUMNS = ['family', 'event_id', 'local_datetime', 'tz', 'announce_ist', 'announce_time_basis', 'first_eligible_session', 'status',
           'reference_period', 'rate_before', 'rate_after', 'change_bp', 'target_lower_before', 'target_upper_before',
           'target_lower_after', 'target_upper_after', 'crr_change_bp', 'crr_text', 'stance_text', 'vote_text', 'dissent_count',
           'fred_crosscheck', 'headline_value', 'headline_definition', 'value_status', 'source_url', 'source_file', 'source_sha256', 'notes']


def norm(t):
    return re.sub(r'\s+', ' ', t.replace('‑', '-').replace('‐', '-').replace('–', '-').replace('—', '-')
                  .replace('\xa0', ' ').replace('’', "'")).strip()


def frac(x):
    """'4-1/4' -> 4.25, '4' -> 4.0, '3-3/4' -> 3.75, '1/4' -> 0.25"""
    x = x.strip()
    m = re.fullmatch(r'(\d+)-(\d)/(\d)', x)
    if m:
        return int(m.group(1)) + int(m.group(2)) / int(m.group(3))
    m = re.fullmatch(r'(\d)/(\d)', x)
    if m:
        return int(m.group(1)) / int(m.group(2))
    return float(x)


class Ctx:
    def __init__(self, ctx):
        self.__dict__.update(ctx)
        self.ledger = []
        self.inv = []
        self.hdr = {'User-Agent': ctx['browser_ua']}

    def doc(self, url, rel, family, kind='html'):
        """GET a source document, save gzip of exact bytes, write receipt. Returns (text, receipt) or (None, receipt)."""
        rec = self.cached(rel)
        if rec is None:
            r, rec = self.http_get(url, headers=self.hdr, timeout=(10, 60), retries=3, backoff=3, pause=0.3)
            rec |= dict(provider=family, document_kind=kind)
            if r is None or r.status_code != 200:
                self.fail(family, family, url, f"HTTP {rec.get('http_status')} {rec.get('error', '')}")
                self.record(None, rec)
                return None, rec
            self.put_bytes(rel, r.content, gz=rel.endswith('.gz'))
            rec['saved_form'] = 'gzip of exact response bytes' if rel.endswith('.gz') else 'exact response bytes'
            rec['rows'] = 1
            rec = self.record(rel, rec)
        raw = (OUT / rel).read_bytes()
        raw = gzip.decompress(raw) if rel.endswith('.gz') else raw
        return raw, rec

    def when(self, ts):
        return self.eligible(ts, self.cutoffs, self.days)


# ------------------------------------------------------------------------------------------------------------ RBI
def rbi_text(raw):
    s = BeautifulSoup(raw, 'lxml')
    return norm(s.get_text('\n', strip=True).replace('\n', ' \n '))


def rbi_head(raw):
    t = BeautifulSoup(raw, 'lxml').get_text('\n', strip=True)
    m = re.search(r'Date\s*:\s*([A-Z][a-z]{2} \d{1,2}, \d{4})\n(.+)', t)
    return (pd.Timestamp(m.group(1)).strftime('%Y-%m-%d'), norm(m.group(2))) if m else (None, None)


def rbi_probe(c, prid, cache):
    if prid in cache:
        return cache[prid]
    if len(c.ledger) % 20 == 19:
        save('sources/events/rbi/prid-scan-ledger.json', dict(purpose='partial ledger (run in progress)', probes=c.ledger))
    url = RBI_PR.format(prid)
    r, rec = c.http_get(url, headers=c.hdr, timeout=(10, 60), retries=2, backoff=3, pause=0.3)
    d, title = (rbi_head(r.content) if r is not None and r.status_code == 200 else (None, None))
    rec |= dict(prid=prid, page_date=d, title=(title or '')[:160], saved=False)
    c.ledger.append(rec)
    cache[prid] = (d, title, r.content if r is not None and r.status_code == 200 else None)
    return cache[prid]


def first_on_or_after(c, target, cache, lo=59000, hi=64200):
    """Smallest press-release id dated >= target: interpolation search seeded with every id already probed, bisection fallback."""
    def date_of(p):
        for k in range(6):  # skip withdrawn/missing ids
            d = rbi_probe(c, p + k, cache)[0]
            if d:
                return d
        return None
    known = sorted((p, v[0]) for p, v in cache.items() if v[0])
    lo_p, lo_d = lo, None
    hi_p, hi_d = hi, None
    for p, d in known:
        if d < target and p >= lo_p:
            lo_p, lo_d = p, d
        if d >= target and p <= hi_p:
            hi_p, hi_d = p, d
    if lo_d is None:
        lo_d = date_of(lo_p) or '2000-01-01'
    interp = True
    while hi_p - lo_p > 1:
        if interp and hi_d:
            span = max(1, (pd.Timestamp(hi_d) - pd.Timestamp(lo_d)).days)
            g = lo_p + int((hi_p - lo_p) * (pd.Timestamp(target) - pd.Timestamp(lo_d)).days / span)
        else:
            g = (lo_p + hi_p) // 2
        g = min(max(g, lo_p + 1), hi_p - 1)
        width = hi_p - lo_p
        d = date_of(g)
        if d is not None and d < target:
            lo_p, lo_d = g, d
        else:
            hi_p, hi_d = g, d
        interp = (hi_p - lo_p) <= width / 2  # alternate to bisection when interpolation stalls
    return hi_p


def rbi_scan(c, start_day, stop_day, cache, lo=59000):
    """Find the MPC resolution and Governor's statement released in [start_day, stop_day]."""
    p = first_on_or_after(c, start_day, cache, lo=lo)
    found = {}
    misses = 0
    while misses < 8:
        d, title, _ = rbi_probe(c, p, cache)
        if d is None:
            misses += 1
        else:
            misses = 0
            if d > stop_day:
                break
            t = (title or '').lower()
            if 'resolution of the monetary policy committee' in t and 'resolution' not in found:
                found['resolution'] = (p, d, title)
            if re.search(r"governor.s statement", t) and 'governor' not in found:
                found['governor'] = (p, d, title)
            if len(found) == 2:
                break
        p += 1
    return found, p


def schedule_dates(text, fy):
    """Decision (last) day of each meeting listed in a 'Meeting Schedule of the MPC' release."""
    out = []
    for m in re.finditer(r'([A-Z][a-z]+)\s+(\d{1,2})(?:\s*(?:,|to|and|-)\s*\d{1,2})*\s*(?:,\s*)?(\d{4})', text):
        mon = MONTHS.get(m.group(1).lower())
        if not mon:
            continue
        nums = [int(x) for x in re.findall(r'\d{1,2}', m.group(0)[:-4])]
        out.append(pd.Timestamp(int(m.group(3)), mon, max(nums)).strftime('%Y-%m-%d'))
    return sorted(set(out))


BOUND = re.compile(r'(?<!\d)\.(?!\d)|;|:')


def clause(text, j, back=500, fwd=400):
    """The clause/sentence of `text` containing position j (sentence ends ignore decimal points)."""
    starts = [m.end() for m in BOUND.finditer(text, max(0, j - back), j)]
    a = starts[-1] if starts else max(0, j - back)
    m = BOUND.search(text, j, j + fwd)
    return text[a:(m.start() + 1) if m else j + fwd].strip()


def parse_resolution(text):
    i = text.find('policy repo rate')
    w = text[max(0, i - 400):i + 500] if i >= 0 else ''
    res = dict(rate_before='', rate_after='', change_bp='', decision_text='', stance_text='', vote_text='', parse_ok=False, change_stated=True)
    m = re.search(r'(reduce|cut|lower|increase|raise|hike)\w*\s+the\s+policy repo rate[^.;]{0,160}?by\s+(\d+)\s*(?:basis points|bps|bp)\b[^;]{0,40}?to\s+(\d+(?:\.\d+)?)\s*per\s*cent', w)
    if m:
        bp = int(m.group(2)) * (-1 if m.group(1).lower() in ('reduce', 'cut', 'lower') else 1)
        after = float(m.group(3))
        res.update(rate_after=after, change_bp=bp, rate_before=round(after - bp / 100, 4), parse_ok=True, decision_text=m.group(0))
    else:
        m = re.search(r'(?:keep|kept|leave|left|maintain|retain)\w*\s+the\s+policy repo rate[^.;]{0,120}?(?:unchanged\s+)?at\s+(\d+(?:\.\d+)?)\s*per\s*cent', w)
        if m:
            res.update(rate_after=float(m.group(1)), rate_before=float(m.group(1)), change_bp=0, parse_ok=True, decision_text=m.group(0))
        else:  # direction + new level stated, size not stated (e.g. 'reduce the policy repo rate ... to 5.25 per cent')
            m = re.search(r'(reduce|cut|lower|increase|raise|hike)\w*\s+the\s+policy repo rate[^.;]{0,120}?to\s+(\d+(?:\.\d+)?)\s*per\s*cent', w)
            if m:
                res.update(rate_after=float(m.group(2)), parse_ok=True, decision_text=m.group(0), change_stated=False,
                           direction=-1 if m.group(1).lower() in ('reduce', 'cut', 'lower') else 1)
    v = re.search(r'MPC\s+(?:unanimously\s+)?voted\s+([^.]{0,60}?)\s+to\s', w) or re.search(r'(unanimously|by a \d[-\s]?\d majority|\d\s*-\s*\d majority)', w)
    if v:
        res['vote_text'] = v.group(0)[:120]
    js = re.compile(r'\bstance\b').search(text, i if i >= 0 else 0)  # word match ('circumstances' must not count)
    if js:
        res['stance_text'] = clause(text, js.start())[:300]
    return res


def parse_crr(text):
    """Only an explicit CRR decision sentence counts (backward references to earlier cuts are ignored)."""
    m = re.search(r'(reduce|cut|lower|increase|raise|hike)\w*\s+the\s+cash reserve ratio(?:\s*\(CRR\))?\s+by\s+(\d+)\s*(?:basis points|bps)', text, re.I)
    if not m:
        return '', ''
    sign = -1 if m.group(1).lower() in ('reduce', 'cut', 'lower') else 1
    return sign * int(m.group(2)), clause(text, m.start(), back=300)[:400]


def rbi(c):
    rows = []
    cache = {}
    led = OUT / 'sources/events/rbi/prid-scan-ledger.json'
    if led.is_file():  # re-use earlier probes (id -> date/title) instead of re-fetching
        for x in json.loads(led.read_text(encoding='utf-8')).get('probes', []):
            if x.get('http_status') == 200:
                cache[x['prid']] = (x.get('page_date'), x.get('title'), None)
                c.ledger.append(x | {'reused_from_ledger': True})
    raw, rec_page = c.doc(RBI_POLICY_PAGE, 'sources/events/rbi/annualpolicy-fy2026-27.html.gz', 'rbi')
    links = []
    if raw is not None:
        h = norm(raw.decode('utf-8', 'replace'))
        for m in re.finditer(r'Resolution of the Monetary Policy Committee[^<]*<BR>\s*<DIR>\s*<li><a href="([^"]+prid=(\d+))"', h, re.I):
            links.append(int(m.group(2)))
        gov = [int(x) for x in re.findall(r'prid=(\d+)"[^>]*>\s*Governor.s Statement', h)]
    else:
        gov = []
    # schedules -> meeting decision days
    sched = {}
    for fy, prid in RBI_SCHEDULES.items():
        raw_s, rec_s = c.doc(RBI_PR.format(prid), f'sources/events/rbi/schedule-{fy}-prid{prid}.html.gz', 'rbi')
        if raw_s is None:
            continue
        txt = rbi_text(raw_s)
        k = txt.find('Meeting Schedule')
        days = [d for d in schedule_dates(txt[k:k + 1500], fy) if '2025-01-01' <= d <= '2027-03-31']
        for d in days:
            sched[d] = (fy, prid, rec_s)
    # resolutions: FY2026-27 from the policy page; earlier meetings located by press-release id scan around scheduled dates
    # FY2026-27 resolutions are linked from the policy page; scan only earlier meetings (all meetings if the page failed)
    targets = sorted(d for d in sched if d <= POST_FREEZE_LAST and (not links or d < '2026-04-01'))
    found = {}
    for p in links:
        found[p] = None
    lo = 59000
    scan_targets = [('2025-02-05', '2025-02-10')] + [((pd.Timestamp(d) - pd.Timedelta(days=2)).strftime('%Y-%m-%d'),
                                                       (pd.Timestamp(d) + pd.Timedelta(days=2)).strftime('%Y-%m-%d')) for d in targets]
    resolutions = {}
    for a, b in scan_targets:
        if b > POST_FREEZE_LAST:
            continue
        hit, last = rbi_scan(c, a, b, cache, lo=lo)
        if 'resolution' in hit:
            resolutions[hit['resolution'][0]] = hit
            lo = hit['resolution'][0]
        else:
            c.fail('rbi_policy', 'rbi', RBI_PR.format('<scan>'), f'no MPC resolution press release found between {a} and {b}')
    for p in links:
        if p not in resolutions:
            resolutions[p] = {'resolution': (p, None, None)}
            g = [x for x in gov if abs(x - p) <= 3]
            if g:
                resolutions[p]['governor'] = (g[0], None, None)
    seen_days = set()
    for p, hit in sorted(resolutions.items()):
        raw_r, rec_r = c.doc(RBI_PR.format(p), f'sources/events/rbi/mpc-resolution-prid{p}.html.gz', 'rbi')
        if raw_r is None:
            continue
        day, title = rbi_head(raw_r)
        if day in seen_days:
            continue
        seen_days.add(day)
        txt = rbi_text(raw_r)
        res = parse_resolution(txt)
        crr_bp, crr_txt, gov_note = '', '', ''
        if 'governor' in hit:
            gp = hit['governor'][0]
            raw_g, rec_g = c.doc(RBI_PR.format(gp), f'sources/events/rbi/governor-statement-prid{gp}.html.gz', 'rbi')
            if raw_g is not None:
                crr_bp, crr_txt = parse_crr(rbi_text(raw_g))
                gov_note = f"CRR parsed from Governor's statement {RBI_PR.format(gp)} (saved {rec_g.get('saved_file')}, sha256 {rec_g.get('saved_sha256')})"
        else:
            gov_note = "Governor's statement not located; CRR not assessed"
        if not crr_txt:
            crr_bp2, crr_txt2 = parse_crr(txt)
            if crr_txt2:
                crr_bp, crr_txt = crr_bp2, crr_txt2
        ts = pd.Timestamp(day + ' 10:00').tz_localize(IST)
        rows.append(dict(family='rbi_policy', event_id=f'RBI_MPC_{day}', local_datetime=ts.isoformat(), tz=IST, announce_ist=ts.isoformat(),
                         announce_time_basis='assumed 10:00 IST (resolution release does not state a statement time)',
                         first_eligible_session=c.when(ts), status='decided', reference_period=title,
                         rate_before=res['rate_before'], rate_after=res['rate_after'], change_bp=res['change_bp'],
                         crr_change_bp=crr_bp if crr_txt else '',
                         crr_text=crr_txt or ("no CRR decision sentence in Governor's statement or resolution" if 'governor' in hit else 'not assessed'),
                         stance_text=res['stance_text'], vote_text=res['vote_text'],
                         headline_value=res['rate_after'], headline_definition='policy repo rate after decision (per cent)',
                         value_status='parsed_from_official_release' if res['parse_ok'] else 'unparsed_check_source',
                         source_url=RBI_PR.format(p), source_file=rec_r.get('saved_file'), source_sha256=rec_r.get('saved_sha256'),
                         notes='; '.join(x for x in [f"decision text: {res['decision_text'][:200]}", gov_note] if x),
                         _derive=res['parse_ok'] and not res['change_stated']))
    # size not stated in the release -> derive from the preceding resolution's rate (flagged)
    rows.sort(key=lambda r: r['local_datetime'])
    prev = None
    for r in rows:
        if r.get('_derive') and prev is not None and prev.get('rate_after') not in ('', None):
            r['rate_before'] = prev['rate_after']
            r['change_bp'] = int(round((r['rate_after'] - prev['rate_after']) * 100))
            r['notes'] += f"; change size not stated in release: rate_before/change_bp derived from preceding resolution ({prev['event_id']})"
        elif r.get('_derive'):
            r['value_status'] = 'partially_parsed_change_unknown'
        r.pop('_derive', None)
        prev = r
    # scheduled (future) meetings, no outcome
    for d, (fy, prid, rec_s) in sorted(sched.items()):
        if d <= POST_FREEZE_LAST or d > LAST:
            continue
        ts = pd.Timestamp(d + ' 10:00').tz_localize(IST)
        rows.append(dict(family='rbi_policy', event_id=f'RBI_MPC_{d}', local_datetime=ts.isoformat(), tz=IST, announce_ist=ts.isoformat(),
                         announce_time_basis='assumed 10:00 IST; scheduled meeting end date', first_eligible_session=c.when(ts),
                         status='scheduled', value_status='scheduled_no_outcome', source_url=RBI_PR.format(prid),
                         source_file=rec_s.get('saved_file'), source_sha256=rec_s.get('saved_sha256'),
                         notes=f'MPC meeting schedule {fy}'))
    # scheduled-vs-actual reconciliation note
    actual = {r['local_datetime'][:10] for r in rows if r['status'] == 'decided'}
    for d in sorted(sched):
        if d <= POST_FREEZE_LAST and d not in actual:
            near = [a for a in actual if abs((pd.Timestamp(a) - pd.Timestamp(d)).days) <= 3]
            for r in rows:
                if r['status'] == 'decided' and r['local_datetime'][:10] in near:
                    r['notes'] += f'; schedule release listed meeting end {d}, actual resolution dated {r["local_datetime"][:10]}'
    save('sources/events/rbi/prid-scan-ledger.json', dict(purpose='locate MPC resolutions / Governor statements by press-release id (GET only); pages not saved',
                                                          probes=c.ledger))
    return rows


# ----------------------------------------------------------------------------------------------------------- FOMC
def fomc(c):
    rows = []
    raw, rec = c.doc(FED_CAL, 'sources/events/fomc/fomccalendars.html.gz', 'fomc')
    if raw is None:
        return rows
    s = BeautifulSoup(raw, 'lxml')
    tidy = c.tidy
    tar = {k: tidy[tidy.series == k].set_index('local_day').close for k in ('fred_dfedtaru', 'fred_dfedtarl')}
    for panel in s.select('div.panel'):
        head = norm(panel.get_text(' ', strip=True))[:30]
        y = re.match(r'(20\d\d) FOMC Meetings', head)
        if not y or y.group(1) not in ('2025', '2026'):
            continue
        year = int(y.group(1))
        for row in panel.select('div.fomc-meeting'):
            mon = norm(row.select_one('.fomc-meeting__month').get_text(' ', strip=True))
            dtxt = norm(row.select_one('.fomc-meeting__date').get_text(' ', strip=True))
            hrefs = [a.get('href') for a in row.find_all('a') if a.get('href')]
            stmt = next((h for h in hrefs if re.search(r'/newsevents/pressreleases/monetary\d{8}a\.htm$', h)), None)
            if 'notation vote' in dtxt.lower() or 'unscheduled' in dtxt.lower():
                if not stmt or 'Longer-Run' in row.get_text(' ', strip=True):
                    continue
            mon_first = mon.split('/')[-1].strip().lower()
            last_day = int(re.findall(r'\d+', dtxt)[-1])
            if stmt:
                day = pd.Timestamp(stmt[-13:-5]).strftime('%Y-%m-%d')
            else:
                day = pd.Timestamp(year, MONTHS[mon_first], last_day).strftime('%Y-%m-%d')
            sep = '*' in dtxt
            if stmt is None:
                if day <= POST_FREEZE_LAST:
                    c.fail('fomc_decision', 'fomc', FED_CAL, f'no statement link for meeting {day}')
                    continue
                ts = pd.Timestamp(day + ' 14:00').tz_localize(ET)
                rows.append(dict(family='fomc_decision', event_id=f'FOMC_{day}', local_datetime=ts.isoformat(), tz=ET,
                                 announce_ist=ts.tz_convert(IST).isoformat(), announce_time_basis='scheduled 14:00 ET (customary statement time)',
                                 first_eligible_session=c.when(ts), status='scheduled', reference_period=f'{mon} {dtxt} {year}',
                                 value_status='scheduled_no_outcome', source_url=FED_CAL, source_file=rec.get('saved_file'),
                                 source_sha256=rec.get('saved_sha256'), notes='SEP meeting' if sep else ''))
                continue
            raw_s, rec_s = c.doc(FED + stmt, f'sources/events/fomc/statement-{day}.html.gz', 'fomc')
            if raw_s is None:
                continue
            ss = BeautifulSoup(raw_s, 'lxml')
            art = ss.select_one('#article') or ss
            t = norm(art.get_text(' ', strip=True))
            tm = re.search(r'For release at (\d{1,2}):(\d{2}) ([ap])\.m\. (EDT|EST|ET)', t)
            if tm:
                hh = int(tm.group(1)) % 12 + (12 if tm.group(3) == 'p' else 0)
                ts = pd.Timestamp(f'{day} {hh:02d}:{tm.group(2)}').tz_localize(ET)
                basis = f'stated in release: {tm.group(0)}'
            else:
                ts = pd.Timestamp(day + ' 14:00').tz_localize(ET)
                basis = 'assumed 14:00 ET (time not parsed from release)'
            lo_a = up_a = None
            change = ''
            m = re.search(r'decided to (lower|raise|maintain|reduce|increase)\s+the target range for the federal funds rate'
                          r'(?:\s+by\s+([\d/-]+)\s+percentage point)?\s+(?:to|at)\s+([\d/-]+)\s+to\s+([\d/-]+)\s+percent', t)
            if m:
                lo_a, up_a = frac(m.group(3)), frac(m.group(4))
                if m.group(1) in ('maintain',):
                    change = 0
                else:
                    sign = -1 if m.group(1) in ('lower', 'reduce') else 1
                    change = int(round(sign * frac(m.group(2)) * 100)) if m.group(2) else ''
            lo_b = up_b = None
            if lo_a is not None and change != '':
                lo_b, up_b = lo_a - change / 100, up_a - change / 100
            # dissents
            dissent, dtext = 0, ''
            v = re.search(r'approved the following statement for release by a (\d+)\s*-\s*(\d+) vote', t)
            if v:
                dissent, dtext = int(v.group(2)), v.group(0)
            va = re.search(r'Voting against (?:the|this) action (?:was|were)(.+?)(?:For media inquiries|Implementation Note|$)', t)
            if va:
                seg = va.group(1)
                pieces = seg.split(', who')
                n = 0
                for k, piece in enumerate(pieces[:-1] if len(pieces) > 1 else pieces):
                    if k > 0:
                        piece = piece[max(piece.rfind(';'), piece.rfind('meeting')) + 1:]
                    n += len(re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z]\.)*\s+[A-Z][a-zA-Z\-]+\b', piece))
                if not v:
                    dissent = n
                dtext = (dtext + ' | ' if dtext else '') + ('Voting against the action' + seg)[:400]
            # FRED cross-check: target on decision day (before) vs next day (after)
            nxt = (pd.Timestamp(day) + pd.Timedelta(days=1)).strftime('%Y-%m-%d')
            fb = (tar['fred_dfedtarl'].get(day), tar['fred_dfedtaru'].get(day))
            fa = (tar['fred_dfedtarl'].get(nxt), tar['fred_dfedtaru'].get(nxt))
            if None in fa or None in fb or any(pd.isna(x) for x in fa + fb):
                chk = 'FRED target range not available for both sides'
            else:
                ok = lo_a is not None and abs(fa[0] - lo_a) < 1e-9 and abs(fa[1] - up_a) < 1e-9 and (lo_b is None or abs(fb[0] - lo_b) < 1e-9)
                chk = f"FRED {day}: {fb[0]}-{fb[1]} -> {nxt}: {fa[0]}-{fa[1]} ({'match' if ok else 'MISMATCH'})"
            rows.append(dict(family='fomc_decision', event_id=f'FOMC_{day}', local_datetime=ts.isoformat(), tz=ET,
                             announce_ist=ts.tz_convert(IST).isoformat(), announce_time_basis=basis, first_eligible_session=c.when(ts),
                             status='decided', reference_period=f'{mon} {dtxt} {year}' + (' (SEP)' if sep else ''),
                             target_lower_before=lo_b, target_upper_before=up_b, target_lower_after=lo_a, target_upper_after=up_a,
                             change_bp=change, dissent_count=dissent, vote_text=dtext, fred_crosscheck=chk,
                             headline_value=up_a, headline_definition='upper limit of fed funds target range after decision (percent)',
                             value_status='parsed_from_official_release' if lo_a is not None else 'unparsed_check_source',
                             source_url=FED + stmt, source_file=rec_s.get('saved_file'), source_sha256=rec_s.get('saved_sha256'),
                             notes=f"calendar {rec.get('saved_file')}" + ('' if m else '; target range sentence not parsed')))
    return rows


# ------------------------------------------------------------------------------------------------------- US CPI
def us_cpi(c):
    rows = []
    p = c.V20 / 'first-release-cpi.csv'
    if not p.is_file():
        c.fail('us_cpi_first', 'v20', str(p), 'V20 first-release-cpi.csv missing')
        return rows
    z = pd.read_csv(p)
    fsha = sha(p)
    for r in z.itertuples(index=False):
        pdf = c.V20 / r.file
        ok = pdf.is_file() and sha(pdf) == r.sha256
        ts = pd.Timestamp(r.release + ' 08:30').tz_localize(ET)
        rows.append(dict(family='us_cpi_first', event_id=f'US_CPI_{r.release}', local_datetime=ts.isoformat(), tz=ET,
                         announce_ist=ts.tz_convert(IST).isoformat(), announce_time_basis='BLS standard 08:30 ET release time',
                         first_eligible_session=c.when(ts), status='released', reference_period=r.observed_month,
                         headline_value=r.mom_first, headline_definition='CPI-U all items, seasonally adjusted, 1-month % change, first release',
                         value_status='first_release_reused_from_V20' if ok else 'first_release_reused_from_V20_PDF_HASH_MISMATCH',
                         source_url=r.source, source_file=pdf.relative_to(ROOT).as_posix(), source_sha256=r.sha256,
                         notes=f"provenance: {p.relative_to(ROOT).as_posix()} sha256={fsha}; V20 eligible={r.eligible}; "
                               f"PDF hash re-verified={'yes' if ok else 'NO'}"))
    c.inv.append(dict(series='event_us_cpi_first', category='policy', provider='V20 (FRASER BLS PDFs)', ticker_or_id='first-release-cpi.csv',
                      instrument_definition='US CPI first-release headline MoM SA', first_day=z.release.min(), last_day=z.release.max(),
                      n_frozen=int((z.release <= FREEZE).sum()), n_post_freeze=int((z.release > FREEZE).sum()),
                      availability_rule='08:30 ET on release date', publication_lag='scheduled release', revision_status='first release (unrevised by construction)',
                      prior_cache_check=f'reused by reference; sha256 {fsha}', status='ok',
                      notes='no Jan-2025 release row in V20 file (Dec-2024 CPI); Oct-2025 CPI not published (US government shutdown) per V20 file gaps'))
    return rows


# ------------------------------------------------------------------------------------------------------- Budget
def budget(c):
    rows = []
    sess = pd.read_csv(V27 / 'database/daily-realized-measures.csv', usecols=['day', 'bars', 'special_session'])
    ssha = sha(V27 / 'database/daily-realized-measures.csv')
    raw, rec = c.doc(BUDGET_PAGE, 'sources/events/budget/indiabudget-home.html.gz', 'budget')
    page_txt = norm(BeautifulSoup(raw, 'lxml').get_text(' ', strip=True)) if raw is not None else ''
    for d in ('2025-02-01', '2026-02-01'):
        x = sess[sess.day == d]
        wk = pd.Timestamp(d).day_name()
        has = len(x) == 1
        y = int(d[:4])
        cite = re.search(rf'(?:1st|1)\s+February,?\s+{y}|February\s+1,?\s+{y}|01[./-]02[./-]{y}', page_txt)
        ts = pd.Timestamp(d + ' 11:00').tz_localize(IST)
        rows.append(dict(family='india_union_budget', event_id=f'IN_BUDGET_{d}', local_datetime=ts.isoformat(), tz=IST,
                         announce_ist=ts.tz_convert(IST).isoformat(), announce_time_basis='assumed 11:00 IST (customary start of Budget speech)',
                         first_eligible_session=c.when(ts), status='presented' if has else 'unverified',
                         reference_period=f'Union Budget {y}-{str(y + 1)[2:]}',
                         value_status='date_verified_by_nse_special_session' if has else 'date_unverified',
                         source_url=(BUDGET_PAGE if cite else ''), source_file=(V27 / 'database/daily-realized-measures.csv').relative_to(ROOT).as_posix(),
                         source_sha256=ssha,
                         notes=(f'NSE held a {wk} session on {d} ({int(x.bars.iloc[0])} one-minute bars) per V27 session list' if has else 'no NSE weekend session found')
                               + (f"; official page text cites '{cite.group(0)}' (saved {rec.get('saved_file')})" if cite else
                                  ('; indiabudget.gov.in home page retrieved but does not state the date' if raw is not None else '; indiabudget.gov.in not retrievable'))))
    return rows


# ----------------------------------------------------------------------------------------------------- MOSPI / BLS
def mospi(c):
    """India CPI and GDP release dates (MOSPI). Implemented in mospi_events(); kept separate so failures are isolated."""
    try:
        return mospi_events(c)
    except Exception as e:  # a parsing failure must not take down the rest of the calendar
        c.fail('india_cpi/india_gdp', 'mospi', 'https://www.mospi.gov.in', f'{type(e).__name__}: {e}')
        return []


MOSPI = 'https://www.mospi.gov.in/'
MOSPI_ARC_API = 'https://www.mospi.gov.in/api/documents/get-latest-release-calender'
# Document locators identified during source discovery (MOSPI latest-release pages and the legacy press_release folder).
# They are only locators: every date/time below is read from the downloaded document's own embargo line.
MOSPI_DOCS = {
    'india_cpi': [
        'sites/default/files/press_release/CPI_PR_13Jan25.pdf', 'sites/default/files/press_release/CPI_PR_12Feb25.pdf',
        'sites/default/files/press_release/CPI_PR_12Mar25.pdf', 'sites/default/files/press_release/CPI_PR_15Apr25.pdf',
        'sites/default/files/press_release/CPI_PR_13May25.pdf', 'sites/default/files/press_release/CPI_PR_12Jun25.pdf',
        'uploads/latestReleases/latest_release_1757763595336_9e587826-e067-463c-aa4c-d6cbf929272d_CPI_PR_12sep25.pdf',
        'uploads/latestReleases/latest_release_1765535195348_9e92bc5c-fe73-44ac-bfb8-d587b1f59218_Press_Release_CPI_November_2025.pdf',
        'uploads/latestReleases/latest_release_1768213461321_53cd35fd-1bbc-4b43-b92d-8fb67474ee74_Press_Release_of_CPI_for_December_2025.pdf',
        'uploads/latestReleases/latest_release_1770891893893_6b458c0a-c327-4fef-a554-41131ea67273_Press_Relase_of_CPI_for_Jan26.pdf',
        'uploads/latestReleases/latest_release_1773310539387_714ce3b5-4644-4aef-b2e3-64433640a9c3_Press_Release_of_CPI_February_2026.pdf',
        'uploads/latestReleases/latest_release_1776075408775_60ad93d0-aedc-405b-864a-d1e965e7ba40_Press_Release_of_CPI_March_2026.pdf',
        'uploads/PressRelease/CPI Press Release of April 2026.pdf',
        'uploads/latestReleases/latest_release_1781259853555_04875571-19f2-4830-9cad-3a1bfd5992e1_Press_Release_of_CPI_for_May_2026.pdf',
        'uploads/latestReleases/latest_release_1783937698596_1013f1a1-3400-41aa-b4f4-5bbff10db7b7_Press_Release_of_CPI_for_June_2026.pdf',
        'uploads/latestReleases/latest_release_1786529680747_3113661d-1a2b-4b9a-af06-b340193ef9a0_Press_Release_CPI_July_2026.pdf',
        'uploads/latestReleases/latest_release_1789381904344_6c792dcf-8a9f-4fca-93d3-99d833bdb358_Press_Release_of_CPI_for_August_2026.pdf',
        'uploads/latestReleases/latest_release_1791800601071_643518af-5320-4e52-b78c-75c92b83885b_Press_Release_for_the_month_of_September,_2026.pdf',
        'uploads/latestReleases/latest_release_1794478693814_7c90e80f-9e64-4aa4-b44a-1dc727b0fed9_Press_Release_of_CPI_for_October_2026_.pdf',
    ],
    'india_gdp': [
        'uploads/latestReleases/latest_release_1764326214920_fc47e094-3e61-42c3-a494-b4dc5f9dc5fd_GDP_Press_Note_on_Q2_2025-26N.pdf',
        'uploads/latestReleases/latest_release_1781177791292_64ed3233-1794-4aef-9410-a371ce44a028_latest_release_1772189865181_f040336d-bc57-4aed-b80f-586d9ccb279e_Press_Note_on_New_Series_of_GDP_Estimates_with_Base_Year_2022-23_27022026-F.pdf',
        'uploads/latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf',
        'uploads/latestReleases/latest_release_1788172583113_d65a77cf-240e-4491-82ee-59f78618fa41_Press_Note_on_GDP_Estimates_for_Q1_2026-27.pdf',
    ],
}
MOSPI_GAPS = {'india_cpi': 'no GET-retrievable MOSPI document located for CPI reference months Jun, Jul, Sep and Oct 2025 '
                           '(released mid-Jul to mid-Nov 2025); no event rows created for them (dates not authenticated). '
                           'MOSPI listing/calendar endpoints accept POST only and were not used by this pipeline',
              'india_gdp': 'no GET-retrievable MOSPI document located for quarterly GDP releases covering Q3 FY2024-25, Q4 FY2024-25 and '
                           'Q1 FY2025-26 (released Feb/May/Aug 2025); annual-only notes (e.g. First Advance Estimates) excluded'}
MON3 = {m[:3]: i for m, i in MONTHS.items()}


def pdf_text(raw):
    from io import BytesIO
    from pypdf import PdfReader
    rd = PdfReader(BytesIO(raw))
    return norm(' '.join((p.extract_text() or '') for p in rd.pages[:15]))


def embargo(t):
    m = re.search(r'embargoed.{0,120}?till\s+(\d{1,2})[:.](\d{2})\s*([AaPp])\.?\s*[Mm]\.?\s*(?:of|on)?\s*(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+),?\s*(\d{4})', t)
    if not m or m.group(5)[:3].lower() not in MON3:
        return None, ''
    hh = int(m.group(1)) % 12 + (12 if m.group(3).lower() == 'p' else 0)
    ts = pd.Timestamp(int(m.group(6)), MON3[m.group(5)[:3].lower()], int(m.group(4)), hh, int(m.group(2))).tz_localize(IST)
    return ts, m.group(0)[-80:]


def arc_items(t):
    """Segment the Advance Release Calendar text into dated items; return CPI / quarterly-GDP items."""
    pat = r'(\d{1,2})(?:st|nd|rd|th)\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b'
    starts = [m for m in re.finditer(pat, t) if 'Released on' not in t[max(0, m.start() - 14):m.start()]]
    out = []
    for a, b in zip(starts, starts[1:] + [None]):
        seg = t[a.start():b.start() if b else len(t)]
        fam = 'india_cpi' if re.search(r'All India Consumer Price Index', seg) else 'india_gdp' if 'Quarterly Estimates of GDP' in seg else None
        if not fam:
            continue
        mon = MON3[a.group(2).lower()]
        sched = pd.Timestamp(2026 if mon >= 4 else 2027, mon, int(a.group(1))).strftime('%Y-%m-%d')
        rel = re.search(r'Released on (\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+),?\s*(\d{4})', seg)
        released = pd.Timestamp(int(rel.group(3)), MON3[rel.group(2)[:3].lower()], int(rel.group(1))).strftime('%Y-%m-%d') if rel else ''
        prid = re.search(r'PRID=(\d+)', seg.replace(' ', ''))
        out.append(dict(family=fam, scheduled=sched, released=released, prid=prid.group(1) if prid else '', text=seg[:160]))
    return out


def mospi_events(c):
    from urllib.parse import quote
    rows = []
    # 1. Advance Release Calendar 2026-27 (GET JSON pointer -> PDF)
    arc = []
    raw_j, rec_j = c.doc(MOSPI_ARC_API, 'sources/events/mospi/arc-pointer.json', 'mospi', 'json')
    arc_rec = {}
    if raw_j is not None:
        try:
            u = json.loads(raw_j)['data']['url']
            raw_a, arc_rec = c.doc(MOSPI + quote(u, safe='/'), 'sources/events/mospi/advance-release-calendar-2026-27.pdf', 'mospi', 'pdf')
            if raw_a is not None:
                arc = arc_items(pdf_text_all(raw_a))
        except (ValueError, KeyError, TypeError) as e:
            c.fail('india_cpi/india_gdp', 'mospi', MOSPI_ARC_API, f'ARC pointer parse: {e}')
    # 2. release documents
    done = set()
    for fam, paths in MOSPI_DOCS.items():
        for k, path in enumerate(paths):
            url = MOSPI + quote(path, safe='/')
            raw, rec = c.doc(url, f'sources/events/mospi/{fam}-{k:02d}.pdf', 'mospi', 'pdf')
            if raw is None:
                continue
            try:
                t = pdf_text(raw)
            except Exception as e:  # malformed PDF
                c.fail(fam, 'mospi', url, f'pdf parse {type(e).__name__}')
                continue
            ts, etxt = embargo(t)
            if ts is None:
                c.fail(fam, 'mospi', url, 'embargo date/time not found in document')
                continue
            day = ts.strftime('%Y-%m-%d')
            value, ref, defin = '', '', ''
            if fam == 'india_cpi':
                m = re.search(r'inflation rate based on All India\s+Consumer\s+Price\s+Index\s*\(CPI\).{0,200}?is\s+(-?\d+\.\d+)\s*%', t)
                r = re.search(r'for the month of\s+([A-Za-z]+),?\s+(\d{4})', t, re.I)
                ref = f'{r.group(1).title()} {r.group(2)}' if r else ''
                base = re.search(r'base\s*(?:year)?\s*(\d{4})(?:\s*=\s*100)?', t, re.I)
                defin = f"All India CPI (Combined) year-on-year inflation, first release, % (base {base.group(1) if base else 'n/a'})"
                value = float(m.group(1)) if m else ''
            else:
                m = re.search(r'Real GDP[^%]{0,60}?grow\s+by\s+(-?\d+\.\d+)\s*%\s+in\s+Q([1-4])\s+of\s+FY\s*(\d{4}-\d{2})', t)
                if m:
                    value, ref = float(m.group(1)), f'Q{m.group(2)} FY{m.group(3)}'
                if not m:  # 'Real GDP or GDP at Constant Prices in Q3 of FY 2025-26 is estimated at ..., showing a growth rate of 7.8%'
                    m = re.search(r'Real GDP[^%]{0,40}?in\s+Q([1-4])\s+of\s+FY\s*(\d{4}-\s?\d{2})[^%]{0,220}?growth rate of\s+(-?\d+\.\d+)\s*%', t)
                    if m:
                        value, ref = float(m.group(3)), f"Q{m.group(1)} FY{m.group(2).replace(' ', '')}"
                if not m:
                    m = re.search(r'Q([1-4])\s*,?\s+(?:of\s+)?FY\s*(\d{4}-\d{2})[^%]{0,220}?(?:grow\s+by|growth\s+rate\s+of)\s+(-?\d+\.\d+)\s*%', t)
                    if m:
                        value, ref = float(m.group(3)), f'Q{m.group(1)} FY{m.group(2)}'
                defin = 'Real GDP year-on-year growth for the quarter, first release, %'
            key = (fam, day)
            if key in done:
                continue
            done.add(key)
            match = [a for a in arc if a['family'] == fam and a['released'] == day]
            rows.append(dict(family=fam, event_id=f"{'IN_CPI' if fam == 'india_cpi' else 'IN_GDP'}_{day}", local_datetime=ts.isoformat(), tz=IST,
                             announce_ist=ts.isoformat(), announce_time_basis=f'stated in document embargo line: ...{etxt}',
                             first_eligible_session=c.when(ts), status='released', reference_period=ref,
                             headline_value=value, headline_definition=defin,
                             value_status='first_release_parsed_from_official_document' if value != '' else 'unavailable',
                             source_url=url, source_file=rec.get('saved_file'), source_sha256=rec.get('saved_sha256'),
                             notes=('ARC 2026-27 lists release on same date' + (f" (PIB PRID {match[0]['prid']})" if match[0]['prid'] else '')) if match else
                                   'document locator from MOSPI release pages; date/time from embargo line'))
    # 3. ARC items not covered by a document: released -> date only; future -> scheduled
    for a in arc:
        day = a['released'] or a['scheduled']
        if (a['family'], day) in done or day < FIRST or day > LAST:
            continue
        if a['released']:
            st, vs, basis = 'released', 'unavailable', 'date from ARC "Released on"; 16:00 IST assumed (MOSPI standard)'
        elif a['scheduled'] > POST_FREEZE_LAST:
            st, vs, basis = 'scheduled', 'scheduled_no_outcome', 'ARC scheduled date; 16:00 IST assumed (MOSPI standard); moves to next working day on holidays'
        else:
            continue
        ts = pd.Timestamp(day + ' 16:00').tz_localize(IST)
        done.add((a['family'], day))
        rows.append(dict(family=a['family'], event_id=f"{'IN_CPI' if a['family'] == 'india_cpi' else 'IN_GDP'}_{day}", local_datetime=ts.isoformat(),
                         tz=IST, announce_ist=ts.isoformat(), announce_time_basis=basis, first_eligible_session=c.when(ts), status=st,
                         value_status=vs, source_url=arc_rec.get('url', MOSPI_ARC_API), source_file=arc_rec.get('saved_file'),
                         source_sha256=arc_rec.get('saved_sha256'), notes=f"ARC item: {a['text'][:120]}"))
    for fam, why in MOSPI_GAPS.items():
        c.fail(fam, 'mospi', MOSPI, why)
    return rows


def pdf_text_all(raw):
    from io import BytesIO
    from pypdf import PdfReader
    return norm(' '.join((p.extract_text() or '') for p in PdfReader(BytesIO(raw)).pages))


def bls(c):
    raw, rec = c.doc(BLS_EMPSIT, 'sources/events/bls/empsit-schedule.html.gz', 'bls')
    c.inv.append(dict(series='event_us_employment', category='policy', provider='bls.gov', ticker_or_id=BLS_EMPSIT,
                      instrument_definition='US Employment Situation release dates (optional)', n_frozen=0, n_post_freeze=0,
                      status='failed' if raw is None else 'partial',
                      failure_reason=(f"HTTP {rec.get('http_status')} (BLS blocks automated GETs); not substituted" if raw is None else 'page saved, not parsed')))
    return []


# ------------------------------------------------------------------------------------------------------- build
def build(ctx):
    c = Ctx(ctx)
    fams = {}
    for name, fn in (('rbi_policy', rbi), ('fomc_decision', fomc), ('us_cpi_first', us_cpi), ('india_union_budget', budget),
                     ('mospi', mospi), ('us_employment', bls)):
        t0 = time.time()
        fams[name] = fn(c)
        print(f'  events {name}: {len(fams[name])} rows ({time.time() - t0:.0f}s)', flush=True)
    ev = pd.DataFrame([r for v in fams.values() for r in v]).reindex(columns=COLUMNS)
    ev = ev[(ev.local_datetime.str[:10] >= FIRST) & (ev.local_datetime.str[:10] <= LAST)]
    ev = ev.sort_values(['local_datetime', 'family']).reset_index(drop=True)
    for fam, prov, cat in (('rbi_policy', 'rbi.org.in', 'policy'), ('fomc_decision', 'federalreserve.gov', 'policy'),
                           ('india_union_budget', 'NSE session list (V27) + indiabudget.gov.in', 'policy'),
                           ('india_cpi', 'mospi.gov.in', 'policy'), ('india_gdp', 'mospi.gov.in', 'policy')):
        e = ev[ev.family == fam]
        dec = e[e.status != 'scheduled']
        c.inv.append(dict(series='event_' + fam, category=cat, provider=prov, ticker_or_id=fam,
                          instrument_definition=f'{fam} event calendar 2025-01-01..2026-12-31',
                          first_day=e.local_datetime.str[:10].min() if len(e) else '', last_day=e.local_datetime.str[:10].max() if len(e) else '',
                          n_frozen=int((dec.local_datetime.str[:10] <= FREEZE).sum()), n_post_freeze=int((dec.local_datetime.str[:10] > FREEZE).sum()),
                          availability_rule='announce_ist; first_eligible_session = first NIFTY session S with S 09:10 IST >= announce_ist',
                          publication_lag='official release time (see announce_time_basis)', revision_status='decision/first-release documents; not revised',
                          status='ok' if len(dec) else 'failed',
                          failure_reason='' if len(dec) else 'no authenticated events retrieved',
                          notes=f"value_status counts: {e.value_status.value_counts().to_dict()}"))
    return ev, c.inv
