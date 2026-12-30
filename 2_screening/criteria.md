# Selection rules for the audit sample (criteria.md)

**Version 1.1, 8 December 2026** (v1.0 fixed 6 December 2026). The v1.1 rows only make explicit how to code missing information; they were added before the reviewer's first full-text decision.
Review: *How Day-Ahead Household Load Forecasts Are Evaluated* (F. Tursunov).

This file is the working version of the eligibility criteria in `01_search_protocol.md` §2 and the selection procedure in §7. The protocol says *what* is eligible; this file says *how to decide* borderline cases, so that record 50 is judged the same way as record 1. If this file and the protocol disagree, change both on the same day and log it in §7 below. Do not change anything here after looking at the coded results.

## 1. Criteria and where to check them

A study is included only if it meets **all** of I1–I5.

| # | Include if | Title/abstract stage | Full-text stage |
|---|---|---|---|
| I1 | The forecast target is the electricity load of **single households** (one meter = one dwelling). Many households are fine if each one is forecast and evaluated | "household", "residential customer", "smart meter", "individual" | data section: what one series is |
| I2 | **Day-ahead** horizon (next day from a fixed origin, or 24 h ahead from a rolling origin) at **hourly or finer** resolution. Multi-horizon studies count only if day-ahead results are reported separately | often not stated: unclear goes on | method and results: horizon, step, which results are 24 h |
| I3 | **Real measured** data and a **numeric** evaluation on data not used for training | "simulated", "synthetic" | experiment section, results tables |
| I4 | Published **2014–2026** (year in the database record) | record year | — |
| I5 | Full text in **English** and obtainable | — | — |
| — | Primary study: journal article, conference paper, book chapter or preprint | "review", "survey" | — |

## 2. How to record a decision

- Records are handled in the order of `screen_order` (random, seed 20261123). Do not skip ahead to records that look easier.
- Title/abstract (`ta_decision`): `include`, `maybe` or `exclude`. If unsure, choose `maybe`. Both include and maybe go to full text.
- Full text (`ft_decision`): `include` or `exclude`. Every exclusion gets **one** code in `ft_reason`: the **first** code in the order E1 → E8 that applies.
- E5 (no full text) only after three attempts: university access, author or repository copy, request to the author (ResearchGate or e-mail). If the copy has not arrived by 9 December 2026, code E5.
- Read at least the data, method and results sections before deciding. Put the page that decided it in `ft_note`, e.g. `E2: 1-h-ahead only, p. 6`.
- The AI-suggested decision is written in `ft_note` as `AI: …`. The reviewer's decision is final; when it differs, both stay visible, e.g. `AI: include; FT: exclude E2, only 48-h results, p. 7`.
- An included study is coded in `coding.xlsx` straight away.

## 3. Exclusion codes

| Code | Exclude if |
|---|---|
| E1 | Not single households: feeder, substation, building or multifamily building on one meter, community, city, region, country, commercial or non-residential; aggregates only; appliance-level forecasting without a whole-household target |
| E2 | Not day-ahead or coarser than hourly: only intra-hour or next-hour forecasts; only horizons beyond one day (e.g. 15 days, week, month); daily, monthly or annual totals; typical-profile prediction from survey or static data without a forecast from past load |
| E3 | Only simulated or synthetic test data, or no numeric evaluation on held-out data (in-sample fit only, plots only) |
| E4 | Published before 2014 or after 2026 |
| E5 | Not in English, or full text not obtainable (see §2) |
| E6 | Not a primary study: review, survey, editorial, thesis, pure dataset description |
| E7 | Duplicate, or a shorter version of a study already included (keep the most complete version) |
| E8 | Off-topic: EV charging, heat or gas demand only, PV generation only, control or scheduling without an evaluated load forecast, synthetic profile generation, anything not load forecasting |

## 4. Borderline cases (decided in advance)

| Case | Decision |
|---|---|
| Only the sum of several households is forecast and evaluated | E1 |
| Several households forecast individually, results also shown for their sum | include |
| One global model trained on many households, evaluated per household | include |
| Apartments with their own meters | include |
| Multifamily building or block on one meter | E1 |
| Forecasting appliances (NILM) and summing them into a whole-household forecast that is evaluated | include |
| Forecasting single appliances only | E1 |
| Household with rooftop PV, forecast target is the household's net load | include; write "net load" in `notes` |
| Dataset mixes households and small businesses, results reported for households | include |
| 15-min or 30-min steps | include |
| Daily, monthly or annual totals | E2 |
| Horizon given in steps (e.g. 48 × 30 min = 24 h, 96 × 15 min) | include |
| Only next-hour, or "very short-term" (minutes) forecasts | E2 |
| Several horizons, day-ahead results not reported separately (e.g. only 48 h and 168 h) | E2 |
| Only probabilistic forecasts | include |
| Trained on synthetic or augmented data, tested on real measured data | include |
| Test on simulated data, or fit without held-out data | E3 |
| Dataset paper that also benchmarks forecasting models under I1–I3 | include |
| Dataset description only | E6 |
| Federated, privacy-preserving or clustering method whose day-ahead household forecast is evaluated numerically | include |
| Conference paper and its journal extension | journal version; the other E7 |
| Preprint and published version | published version; the preprint E7 |
| Repository copy of a paper already in the sample (e.g. institutional repository version) | E7 |
| Year differs between preprint and publication | year of the version read |
| Horizon not stated, or the "forecast" is a regression on calendar or weather features with no forecast origin (added 2026-12-08) | E2: I2 cannot be confirmed |
| Unit of the series cannot be identified as single households from the full text (added 2026-12-08) | E1: I1 cannot be confirmed |
| Only an abstract, poster or extended abstract is available (added 2026-12-08) | not a full text: try to find the paper; otherwise E5 |
| "Residential" in the title but the data are utility, zone or system load (added 2026-12-08) | E1 |

A case that is not in this table: decide, add a row with the date here, and apply it to all records already screened.

## 5. Stop rule and sample

- Screening stops when **20** studies have passed full text (protocol §7.4). Report the number of records screened to reach 20.
- Snowballing and the reference tables of Ibrahimov et al. (2026) are a completeness check only: report how many eligible studies they find that the search missed, but do not add them to the 20 (protocol §7.5).
- If the 93 records already screened at title/abstract level are not enough, title/abstract screening continues from record 256 in the same order.

## 6. Reliability

- 10 % of title/abstract decisions are re-screened by the reviewer at least one week later; agreement is reported (protocol §7.6).
- 5 of the 20 included studies are coded by the reviewer without the AI draft; agreement between the AI draft and the reviewer's codes is reported (`codebook.md`, Reliability check).

## 7. Change log

| Date | Change | Why |
|---|---|---|
| 2026-12-06 | Version 1.0 fixed before the first full-text decision | — |
| 2026-12-08 | v1.1: four rows in §4 on missing horizon, unidentifiable unit, poster-only records, "residential" titles with system-level data | cases met in the first AI pre-reading; added before any reviewer decision |
