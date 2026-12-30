# Search report: identification (23 November 2026)

Searches of OpenAlex, Semantic Scholar and arXiv through their public APIs (no accounts), run and de-duplicated with `run_search.py` (who did what: `../AI_USE.md`); protocol in `01_search_protocol_v1.1.md`. This file keeps sections 1–3 of the working report of that day (results, validation, steps); the working notes addressed to the author were left out. Every number can be re-derived with `run_search.py`.

## 1. Result in numbers

| PRISMA 2020 — Identification | n |
|---|---|
| Records identified, OpenAlex | 2,038 |
| Records identified, Semantic Scholar (after title rule; 11,618 before) | 1,810 |
| Records identified, arXiv | 56 |
| **Total identified** | **3,904** |
| Duplicates removed | 1,769 |
| **Records to screen (title/abstract)** | **2,135** |

Overlap between sources: 1,614 records were found by both OpenAlex and Semantic Scholar, 52 by all three, 342 by OpenAlex only, 123 by Semantic Scholar only, 2 by arXiv only and 2 by Semantic Scholar + arXiv. Duplicates were merged by DOI (1,629), arXiv ID (48) and normalised title (92). 36 merged records contain more than one DOI. They are flagged `check_merge = yes`.

Records by year: 2014: 69 · 2015: 73 · 2016: 68 · 2017: 88 · 2018: 94 · 2019: 126 · 2020: 157 · 2021: 199 · 2022: 191 · 2023: 207 · 2024: 240 · 2025: 305 · 2026: 318.

## 2. Validation (did the search find what it must find?)

| Seed | Found? | Record in sheet | Sources |
|---|---|---|---|
| Veit et al. 2014 | yes | R2100 | OpenAlex, Semantic Scholar, arXiv |
| Arora & Taylor 2016 | yes | R2092 | OpenAlex, Semantic Scholar, arXiv (arXiv 1409.2856 merged by title) |
| Ben Taieb et al. 2016 | yes | R1956 | OpenAlex, Semantic Scholar |
| Gajowniczek & Ząbkowski 2017 | yes | R1862 | OpenAlex, Semantic Scholar |
| Shi et al. 2018 | yes | R1858 | OpenAlex, Semantic Scholar |
| Kong et al. 2019 | yes | R1911 | OpenAlex, Semantic Scholar |
| **Haben et al. 2019** | **no** | — | its title (*Short term load forecasting and the effect of temperature at the low voltage level*) has no household term, and OpenAlex holds no abstract for it |
| Kychkin & Chasparis 2021 | yes | R1335 | OpenAlex, Semantic Scholar |
| Sousa & Bernardo 2022 | yes | R1107 | OpenAlex, Semantic Scholar |
| Botman et al. 2025 | yes | R0333 | OpenAlex, Semantic Scholar |
| Meyer et al. 2025 | yes | R0374 | all three (arXiv 2410.09487 merged by DOI) |
| arXiv seed: Moosbrugger et al. 2025 | yes | R0203 | merged with its 2026 journal version (*Next Energy*, 10.1016/j.nxener.2026.100851) |

**Recall on the validation set: 10/11 database seeds (91%) and 2/2 preprint seeds.** The miss is a known cost of the title rule. (Snowballing, planned to recover it, was not carried out; see protocol §9.)

## 3. What was done, step by step

Every step has a row in `02_search_log.csv` with the exact string, filters, hit count and seed result.

1. **Protocol** (`01_search_protocol_v1.1.md`; v1.0 at the time of the search): RQs, eligibility criteria with exclusion codes E1–E8, sources, concept blocks, de-duplication rule, screening procedure, update date. The strings were fixed after the pilot and before the final runs. The document itself was written down while the exports were running (stated in its header).
2. **Pilot on OpenAlex** (P01–P09). Four findings drove the design:
   - *P01:* OpenAlex rejects wildcards in its normal (stemmed) search. The OpenAlex string uses stemming instead.
   - *P02:* blocks A + B + C in title/abstract found 11/11 seeds but **17,355** records, too many to screen.
   - *P03–P04:* adding a horizon block lowered recall to 8/11 and then 3/11. **The horizon is therefore not in the query and is checked at screening.**
   - *P06–P08:* requiring A and C in the **title** cut results to 2,302 with 10/11 seeds. A random sample of 40 showed "model predictive control" papers as the main noise (5/40), so `NOT "predictive control"` was added to the title rule.
3. **Final searches** (F01–F03), all on 23 Nov 2026:
   - OpenAlex: 2,038 records (article 1,201; conference paper 683; preprint 122; book chapter 30; review 2).
   - arXiv: 56 records. No stemming there, so the term variants are spelled out.
   - Semantic Scholar: its bulk API searches title and abstract only, so the A + B + C query returned 11,618 records, all fetched. The same title rule was then applied locally with regular expressions, leaving 1,810. This post-filter is part of the strategy and must be reported as such.
4. **De-duplication** (D01): union of all three sources, merged by DOI, then arXiv ID, then normalised title with years at most 1 apart. Metadata preference: OpenAlex > Semantic Scholar > arXiv.
5. **Yield sample** (`03_precision_sample.csv`): 60 de-duplicated records drawn at random (seed 20261123) and judged **by title only** (AI judgements, see `../AI_USE.md`). This is an estimate for planning, not a screening decision.
   - 38/60 (63%, 95% Wilson CI 51–74%) are plausibly on topic, so they need the abstract read.
   - 21/60 are clearly off topic (heat or hot water, EV charging, PV, control, national level, unrelated uses of "domestic").
   - 1/60 is a review.
   - Several on-topic ones will still fail I1 (aggregates) or I2 (daily resolution).
