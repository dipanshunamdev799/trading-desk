# NIFTY V33 — Availability, latency and clock integrity

A source contributes only after its own completion/publication rule; native 09:10 is never relabeled 08:55.

Fourteen clocks are retained:previous 17:00/18:15;07:00/08:30/08:45/08:55/native 09:10;09:25/10:05/10:20/11:30/12:30/14:00/15:00 IST. The four main candidate clocks are 08:55,10:20,15:00,previous 18:15.

Cash EOD and completed HF summaries use a conservative 16:30 availability. Training labels mature 18:00. Unit-aware FO and exchange-wide participant reports use next-trading-session 08:15. Corporate/IV/exchange breadth snapshots retain their archived decision timestamp and can be stale at an earlier clock; no later 08:55 snapshot is borrowed at 07:00. Foreign market calendars and V22/V28 availability timestamps preserve timezone/DST/holiday rules; foreign closes older than 10 days are unavailable, archived contextual snapshots older than 5 days are unavailable.

NIFTY minuteclose is available after 60 seconds. At 09:25 the last eligible close is 09:24; at 10:05 it is 10:04, and so on. Current opening is supplied only at eligible intraday clocks. GIFT bars carry 5 minutes completion plus 5 minutes publication; new V33 freshness tests permit 20 minutes since eligible publication, equivalent to up to 25 minutes since bar end. Prior-close clocks allow 75 minutes since publication. These differ from the exact old V16 recipe; the exact protected result is replayed independently. The matched prior 15:30 anchor must lie on the previous cash session and within 25 minutes. The vendor alias has no dated expiry map.

Every selected block has available_ns/decision_ns, source day, age eligibility, and a feature-to-source map. Composite GIFT history uses only prior sessions; reliability uses past matured gap errors. Long indicators use only completed cash sessions. Publication buffers remain assumptions where historical receipt time was not retained.

[6524row clock panel](database/panel.csv.gz) · [source-by-clock casebook](database/availability.csv.gz) · [all foreign series casebook](database/global-all-availability.csv.gz) · [independent validation](audit/validation.json) · [implementation repairs](audit/implementation-notes.json). No genuine historical intraday options chains, orderflow, dealer positions, index VWAP or contemporaneous 10:05 stockbreadth are fabricated.

Special-session quote clocks were independently read from the archive:2025-10-21 ends 14:45 ISTand 2026-11-08 ends 15:30 IST. Both precede the 16:30 cashbuffer and 18:00 labelmaturity. The strict 375 minute intraday model excludes these short sessions rather than fabricating regular-hour snapshots. [Exact clock audit](audit/special-session-clocks.csv). Minute highs exceed the official daily high by at most 0.10 indexpoint; no already-touched fixed-barrier event contradicts the official outcome. Last-minute versus officialclose differences are explicitly reconciled, not treated as identical marks. [Price quality](audit/minute-official-price-quality.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
