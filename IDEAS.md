# Idea log

Dated model ideas, kept so that changes happen rarely and in the open: ideas are logged here as they come up and are
only adopted as a new locked version (v4 and so on) at the yearly review, never by editing v2 or v3. The full record of
variants tried, with results, is in `RESEARCH_LOG.md`. Entries are only added, never removed or rewritten. Not
financial advice.

Next review: 2027-10-25.

- 2026-10-25: Crowd-euphoria signal (funding rates + Fear & Greed) added as display only. Proposed as a v4 candidate. A shadow candidate score will be pre-registered and tracked live until the 2027-10-25 review.
  - Display only for now: `crowd.py` writes `data/crowd.json` (Fear & Greed from alternative.me; funding from Deribit,
    with OKX as backup and BitMEX tried for pre-2019 history). The shadow score is not built yet.
- 2026-10-25: Signal review for v4 candidate. Price-stretch family (Mayer, 200W, trend multiple, Pi Cycle) is largely redundant; family averaging already limits its weight. Candidates for the 2027-10-25 review: add crowd euphoria (funding rates + Fear & Greed); consider dropping or down-weighting Pi Cycle ratio (did not fire at the 2025 top) and active addresses (weakened by ETF/exchange custody and off-chain activity); add a long-term-holder selling signal if a free, reliable data source exists. No change to v2/v3.
- 2026-10-26: Data-timing issue found in weekly upkeep. At the 00:30 UTC daily run, CoinMetrics Community had published the 2026-10-25 price but not yet its on-chain fields (MVRV, active addresses, supply). The v2/v3 Heat Score for that day was therefore scored without its on-chain and network families (26.6 instead of about 33), and that scorecard row stays as written (append-only). Proposals, for the owner to decide (not applied): run the daily update later in the UTC day once CoinMetrics has filled the row, or have the daily run wait for a complete row before scoring. The blue band test uses only the price and is unaffected. No change to v2/v3.
- 2026-10-26: Applied (owner decision): the daily run now waits for a complete CoinMetrics row before scoring, with retries until 12:00 UTC the next day and a public note if it is still incomplete then. Operational only; see RESEARCH_LOG.md section 7. No change to v2/v3.
- 2026-10-26: Four new signal candidates logged for the 2027-10-25 review (owner decision): Puell Multiple, futures leverage (open interest vs market cap), spot bitcoin ETF net flows (display only, not scored), and global liquidity (a skeptical test). Pre-registered before any forward data in `pipeline/candidates/PREREG_CANDIDATES.md` (formulas, sources, review rule; hash-locked and timestamped). Tracked daily in a shadow log (`data/candidates/`); not part of the Heat Score. No change to v2/v3.
  - Why: Puell measures miner income vs normal (historically very high near tops); leverage tracks borrowed money building up into tops; liquidity is often cited as bitcoin's driver; ETF flows show new institutional demand since 2024.
  - Caveats: only about 4 cycles to test on, so any rule can look good by chance (overfitting); the history test is in-sample and the author already knows these signals' past behaviour. Free leverage history (CME via CFTC) starts 2018, so only the 2021 and 2025 tops are testable. "Global" liquidity is a US proxy (Fed net liquidity and the dollar), because no timely free global M2 exists. ETF flows: history starts 2024-01, too short to backtest; no free source whose terms allow republishing was found, so it is not shown yet. The forward year will likely have no top, so it mainly tests reliability and false alarms. Adoption would only mean entry into a new frozen v4.
- 2026-10-26: Crowd euphoria candidate, note for the 2027-10-25 review (shadow log): a data-boundary bug in `crowd.py` was fixed on 2026-10-26. Deribit's funding history excludes a record exactly at `start_timestamp`, so the first day of each incremental refetch was averaged from 23 of 24 hourly records (checked: 2026-10-23, funding mean 1.5% high, gauge off by 0.012 points, no published value or zone changed). Fixed by starting the request one hour earlier and re-reading the last 7 days each run; test in `tools/test_crowd_boundary.py`. Past published values are not rewritten, and the crowd gauge has no rows in `data/candidates/shadow_log.csv`; a shadow score built later should use the fixed `crowd.py` and complete days. Details in RESEARCH_LOG.md section 7.
- 2026-11-02: Break test (a), leave one cycle out, on copies of the frozen band (details in `BREAKLOG.md`). Proposals for the
  yearly review, nothing applied: (1) disclose that rho, a geometric mean of successive peak ratios, depends only on the first
  and latest cycle peaks and the number of cycles between them (the middle cycles have no effect); (2) consider a decay
  estimator that uses every cycle; (3) report the spread between the two single-cycle shapes ($379K vs $631K middles at the
  2029 top) as the band's real uncertainty. Caveat: with four cycles, any new estimator can be tuned to fit by chance, so it
  must be pre-registered and graded live, and the 2026-10-25 band stays graded as frozen.
- 2026-12-07: Break test (b), fake random-walk data, on copies of the frozen band (details in `BREAKLOG.md`). Proposals for the yearly review, nothing applied:
  (1) disclose that the band's top-size hit rate on three held-out tops (1 of 3) matches what random-walk data gives (27% to 32%), so size skill is unproven;
  timing is the stronger result (2 of 3 within 30 days, against 6% to 19% on fake data); (2) a future band version needs a fallback when a past
  cycle peak is below the trend line, since rho cannot be computed then (14% to 43% of fake series); (3) keep grading timing and height separately.
  Caveat: three cycles only; the 2026-10-25 band stays graded as frozen.
