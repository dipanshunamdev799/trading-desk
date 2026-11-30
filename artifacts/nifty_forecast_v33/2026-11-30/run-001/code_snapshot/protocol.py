"""Stage-one protocol, written before V33 fitting. Subsequent candidate freeze is separate."""
from .common import *
def main():
    assert not (OUT/'intake-registration.json').exists()
    spec=dict(registered_utc=now(),stage='1 before database/model fitting',scope=[FIRST,FREEZE],development_end=DEV_END,confirmatory=['2026-01-01',FREEZE],exposure='All historical data research-exposed; 2026 is chronological confirmation, never an untouched holdout.',
      clocks=CLOCKS,primary_clocks=CORE,daily_population='All466 official frozen sessions; returns require an in-scope previous close. No pre2025 initialization. Min40 matured labels. Optional long indicators missing until post2025 warmup; no common200day deletion.',
      training=dict(min=MIN_TRAIN,max=MAX_TRAIN,maturity='Same-session labels18:00IST; previous17:00 excludes just-finished labels, previous18:15 includes them. Daily one-session targets disjoint but dependent.',embargo='Strictly label_maturity<decision; one-date validation gap; exclude current and future observations.',scaler='Training medians/SD only; omit duplicates/allmissing/constant features using training rows only; no future imputation.'),
      models='Group ridge residual-location laws; nested penalties25/125 on final past20% validation with one-date gap and min32 inner train. Conservative shallow depth2 tree as separate bounded expert. Fixed equal mixture. No large neural models.',
      discovery='Development08:55 walkforward screens: fixed source groups and five seven-GIFT schemes; targets gap,regular,daily,logRV5,logRange. Rank positive incremental normalized proper loss; nominate top3 groups per target, at most3. Technical comprehensive database but fixed12feature head; other heads<=12. Screen uses latestGIFT+price controls; previous and intraday exactprefix controls. No confirmatory target values used for nomination.',
      budget='18 feature heads including five seven-session GIFT schemes, plus base/price; <=20 heads x5 targets. Development interaction only nominated three plus fixed gap-surprise and volatility state. Confirmatory <=4 coreclocks x5 primitive heads x(4 selected candidate models plus9 baselines),14clock bounded controls. Freeze exact names after development before scoring2026.',
      targets=dict(D1='O/Cprev-1',D2='C/O-1; O unknown in joint premarket law',D3='C/Cprev-1',D4='officialC/latest buffered minute close-1',D5='H,L relative to Cprev/O, unknown suffix extrema beyond last eligible prefix',D6='absolute/squared dailyreturn, RV5subsampled, overnight squared, range, path maxdrawdown/upward excursion; separate definitions',D7=BARRIERS,D8='trend: abs(log(C/O))/log(H/L)>=.65 and abs(C/O-1)>=.25%; range: ratio<=.25; reversal: suffix-to-firsthour opposite signs and abs(firsthour)>=.25%; gapcontinuation: gap*rth>0; gapreversal: gap*rth<0; high/lowRV: RV5 above/below past60 tertiles. Labels only.'),
      coherence='Joint historical paired gap/rth residual donors, positive conditional upper/lower excursions and realized-risk donors. Intraday shares retain buffered prefix, only unobserved suffix predicted; officialclose reconciliation retained. Exact compounding and candle geometry. No invented intrabar order.',
      baselines='Neutral, pastfrequency, momentum,reversal,price ridge,latestGIFT,basisGIFT,gapconditionalRTH,past empirical,Gaussian,Student,HAR,RV/ATR/rawIV where available; exact archived V16/V17 opening and V27 risk reference replay separate original-population tables. Exact protected weekly/monthly archived laws untouched.',
      nulls='99 common date-block21/42 circular-permutation outcome worlds, shuffle joint output vector across dates (within development and confirmation separately), repeat actual development group screening, top3 nomination, nested ridge penalty and confirmatory selection. Conditional on fixed authentic source/target construction and frozen upstream reference parents; not a raw-market simulator or full acquisition refit. Additional delayed/timing-randomized feature falsification.',
      acceptance='Before2026 scoring freeze development-derived thresholds: directionmax(.0025,1%devbaselineBrier); returnCRPSmax(.00005,2%devbaseline); risklog-MSE2%devbaseline. Latergain>0, >=60%positivecalendar-quarter cohorts,21/42block95%lowerbound>0,familymaxnullp<=.05,80/90coverageerror no more.02worse,width<=1.25parent,numerical/coherence/sourcechecks pass,strongest eligible sameclock matched baseline beaten. No automatic promotion.',
      uncertainty='Paired moving blocks5/10/21/42;1000 draws; all calendar months and early/late, nonoverlap count and autocorrelation ESS; no independent-day assumption.',
      restrictions='Researchonly; no orders,trades,operationalforecasts,schedulerchanges,2027targets; preserve all predecessors/postfreeze; no silent source reconstruction or intraday chains.',
      hypotheses={f'H{k}':v for k,v in enumerate(['MAslopes beyondrecentreturns','SevenGIFT beyondlatest','Domesticresidual leadership','Previousclosingstructure','FuturesOIvolume','Strikes beyondpriceIV/randomroundcontrols','Global beyondGIFT','CommoditiesFX','Pointintimebreadth','Complementarymultifactor'],1)})
    save('intake-registration.json',spec)
    target('MISSION.md').write_text(Path(r'C:/Users/dipanshu.namdev/.codex/attachments/05e0ea45-f383-4c44-b39f-dc0270ce9456/Pasted text.txt').read_text(encoding='utf-8'),encoding='utf-8')
    inv=[];narr=[]
    for v in range(1,33):
      folder=ROOT/f'artifacts/nifty_forecast_v{v}'
      paths=sorted(folder.rglob('*.md')) if folder.exists() else []
      for p in paths:
        s=p.read_text(encoding='utf-8',errors='replace')
        narr.append(dict(version=v,path=p.relative_to(ROOT).as_posix(),sha256=sha(p),chars=len(s),title=s.splitlines()[0] if s else '',opening_excerpt=s[:1600],daily_mentions=s.lower().count('daily'),gift_mentions=s.lower().count('gift')))
      for pre in [folder,ROOT/f'research/nifty_forecast_v{v}']:
        for p in pre.rglob('*') if pre.exists() else []:
          if p.is_file() and '__pycache__' not in p.parts and 'forward_runtime' not in p.parts:
            inv.append(dict(version=v,path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
    write('audit/predecessor-before.csv',pd.DataFrame(inv));write('audit/prior-narrative-inventory.csv.gz',pd.DataFrame(narr))
    save('audit/start.json',dict(utc=now(),predecessor_files=len(inv),prior_narratives=len(narr),operational_writes=0))
    print('V33 stage1 registered',len(inv),'predecessor files',len(narr),'narratives',flush=True)
if __name__=='__main__':main()
