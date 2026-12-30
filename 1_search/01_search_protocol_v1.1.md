# Search protocol — review preprint on day-ahead household load forecasting

**Version:** 1.1, 6 December 2026 (v1.0 of 23 November 2026; §7 changed before any full-text decision, see §9). The search strings were fixed after the pilot (P01–P10) and before the final runs. This document was written down while the final exports were running; no string was changed after that. Sections 2 and 7 (eligibility, screening) apply from here on and can still be refined by the reviewer **before** screening starts. Record any change with its date.
**Review:** *How Day-Ahead Household Load Forecasts Are Evaluated: A Structured Review and a Reproducible Baseline Study* (F. Tursunov).
**Design:** semi-systematic review (Snyder 2019), reported following PRISMA 2020 (Page et al. 2021) and PRISMA-S (Rethlefsen et al. 2021).

> Pilot searches (log rows P01–P10) were used to develop the strings in section 4. Pilot searches are part of protocol development. The strings were frozen before the final runs (rows F01–F03).

## 1. Research questions (from the review)

- **RQ1.** To what extent do day-ahead household load forecasting studies follow the recommended evaluation protocol (Ibrahimov et al. 2026, Sect. 2.3.4; Hewamalage et al. 2023)?
- **RQ2.** Against which baselines are reported improvements measured, and how often is a seasonal-naive or persistence-ensemble baseline among them?
- **RQ3.** How much does the conclusion "model X is better" depend on baseline, metric, error aggregation and number of households (shown on REFIT)?

The search serves RQ1 and RQ2: it identifies the primary studies that are audited.

## 2. Eligibility criteria (applied in screening, not in the query)

| # | Include if | Exclude reason code |
|---|---|---|
| I1 | Forecast target is the electricity load of **single households** (one meter = one dwelling). Results can also be reported for aggregates, as long as single households are forecast | E1 not single household (feeder, building stock, national, commercial or non-residential, aggregates only) |
| I2 | **Day-ahead** horizon (next 24 h or next day) at **hourly or finer** resolution. Multi-horizon studies count if day-ahead results are reported separately | E2 not day-ahead / coarser than hourly |
| I3 | **Real measured data** and a **numeric evaluation** on held-out data | E3 simulated data only / no numeric evaluation |
| I4 | Published **2014–2026** | E4 outside dates |
| I5 | Full text in **English** | E5 not English / no full text |
| — | Journal article, conference paper, book chapter (for example LNCS) or preprint. Preprints are kept and marked | E6 not a primary study (review, editorial, thesis, dataset); reviews go to Table 1 |
| — | — | E7 duplicate or extended version of an included study (keep the most complete) |
| — | — | E8 off-topic (wrong concept entirely, e.g. EV charging only, heat demand only, model predictive control) |

Decisions: if unsure at title/abstract stage → include to full-text stage. Borderline cases, the order of exclusion codes and how decisions are recorded are fixed in `criteria.md` (v1.1, 8 December 2026; v1.0 of 6 December).

## 3. Information sources

| Source | Interface | Why | Status |
|---|---|---|---|
| OpenAlex | REST API, `api.openalex.org` (no key) | free, multidisciplinary, includes IEEE, Elsevier, MDPI, Springer metadata, preprints | **searched** |
| Semantic Scholar | Graph API `paper/search/bulk` (no key) | independent index with its own abstract coverage | **searched** |
| arXiv | API `export.arxiv.org/api/query` | preprints (eligible by protocol) | **searched** |
| Scopus, Web of Science | — | standard for systematic reviews; better Elsevier abstract coverage | not searched |
| IEEE Xplore | Command Search (web) | main venue for the topic | not searched |
| Google Scholar | web | supplementary | not searched |
| Snowballing | backward + forward on included studies (Wohlin 2014) | catches studies the string misses (e.g. Haben 2019) | not done |
| Reference review | day-ahead studies in Tables 8–16 of Ibrahimov et al. (2026) | completeness check | **done**: 37 studies, 2 eligible, both found by the search (`reference_check_ibrahimov_tables8-16.xlsx`) |

## 4. Search strategy

### 4.1 Concept blocks

| Block | Concept | Terms |
|---|---|---|
| A | single home | household\*, residential, domestic, dwelling\*, "smart meter\*", "smart metering", "individual home\*", "single home\*", "single-family" |
| B | electricity use | load, "electricity consumption", "electricity demand", "electricity use", "electric\* load", "power consumption", "energy consumption", "energy demand" |
| C | forecasting | forecast\*, predict\* |
| N | noise exclusion | NOT "predictive control" (title) |

**Field rule (precision):** A and C must appear in the **title**; B in title or abstract.
**The horizon is not in the query.** The pilot showed that a horizon block loses recall (P03: 8/11 seeds, P04: 3/11). Authors often do not state the horizon in the abstract. It is checked at screening (criterion I2).

### 4.2 Generic string (for reporting and for Scopus / WoS / IEEE)

```
TITLE: (household* OR residential OR domestic OR dwelling* OR "smart meter*" OR "smart metering"
        OR "individual home*" OR "single home*" OR "single-family")
   AND (forecast* OR predict*)
   NOT "predictive control"
TITLE/ABSTRACT: (load OR "electricity consumption" OR "electricity demand" OR "electricity use"
        OR "electric* load" OR "power consumption" OR "energy consumption" OR "energy demand")
Limits: 2014–2026; English; journal, conference, chapter, preprint
```

Scopus translation (not run):
```
TITLE((household* OR residential OR domestic OR dwelling* OR "smart meter*" OR "smart metering" OR "individual home*" OR "single home*" OR "single-family") AND (forecast* OR predict*) AND NOT "predictive control")
AND TITLE-ABS-KEY(load OR "electricity consumption" OR "electricity demand" OR "electricity use" OR "electric* load" OR "power consumption" OR "energy consumption" OR "energy demand")
AND PUBYEAR > 2013 AND PUBYEAR < 2027 AND LANGUAGE(english)
```
Web of Science translation (not run): `TI=(…A…) AND TI=(forecast* OR predict*) NOT TI="predictive control" AND TS=(…B…)`, years 2014–2026.

### 4.3 Exact strings as run

See `02_search_log.csv` (columns `query` and `filters`) and `run_search.py`, which contain them character for character.

- **OpenAlex** (stemmed search, so no wildcards: OpenAlex rejects wildcards in stemmed search)
  `search.title = ((A) AND (forecast OR predict OR prediction)) NOT "predictive control"`
  `search.title_and_abstract = (B)`
  `filter = publication_year:2014-2026, language:en, type:article|conference-paper|preprint|book-chapter|review`
- **Semantic Scholar** (searches title + abstract only; its syntax uses `+` for AND, `|` for OR and `-` for NOT): the A + B + C query with `year=2014-2026`. The **title rule** (A and C in title, no "predictive control") is then applied to the returned titles with a regular expression (`run_search.py`, `TITLE_A`, `TITLE_C`).
- **arXiv** (no stemming, so term variants are spelled out): `ti:(A variants) AND ti:(C variants) AND abs:(B variants) ANDNOT ti:"predictive control"`, submittedDate 2014–2026.

## 5. Validation set (search must find these)

Eleven in-scope studies known before the search (from `review_refs.bib`, DOIs checked against Crossref on 14 Nov 2026):

| Seed | DOI |
|---|---|
| Veit et al. 2014 | 10.1145/2602044.2602082 |
| Arora & Taylor 2016 | 10.1016/j.omega.2014.08.008 |
| Ben Taieb et al. 2016 | 10.1109/TSG.2016.2527820 |
| Gajowniczek & Ząbkowski 2017 | 10.1371/journal.pone.0174098 |
| Shi et al. 2018 | 10.1109/TSG.2017.2686012 |
| Kong et al. 2019 | 10.1109/TSG.2017.2753802 |
| Haben et al. 2019 | 10.1016/j.ijforecast.2018.10.007 |
| Kychkin & Chasparis 2021 | 10.1016/j.enbuild.2021.111200 |
| Sousa & Bernardo 2022 | 10.3390/app12199844 |
| Botman et al. 2025 | 10.1016/j.apenergy.2024.125168 |
| Meyer et al. 2025 | 10.1109/ACCESS.2025.3648056 |

Plus two preprints for arXiv: Veit et al. (arXiv:1404.0200) and Moosbrugger et al. (arXiv:2501.05000).
Target: every seed found by at least one source. A seed the strings miss is found later by snowballing, and the miss is reported.

## 6. De-duplication rule

Records from all sources are merged. A record is a duplicate if it shares (1) a DOI (case-insensitive, `https://doi.org/` removed), or (2) an arXiv ID (version suffix removed), or (3) a normalised title (accents removed, lower case, non-alphanumerics removed; at least 20 characters long) **and** a publication year differing by at most 1. Preprint and published version of the same paper are **kept as separate records** at this stage if their titles differ. They are merged at full-text stage (E7). The kept record prefers OpenAlex metadata, then Semantic Scholar, then arXiv.

## 7. Screening and selection

1. **Order.** All de-duplicated records are shuffled with `pandas.DataFrame.sample(frac=1, random_state=20261123)`; the position is stored as `screen_order` in `04_screening_sheet`.
2. **Title/abstract.** Records are screened in that order against §2. Title and abstract screening (abstracts from OpenAlex) was AI-assisted (Claude); each decision carries a note and is checked by the reviewer (F. Tursunov). Records 1–255 were screened this way on 5 December 2026: 8 include, 85 maybe, 162 exclude.
3. **Full text.** Records marked include or maybe are read in full in the same order; one exclusion reason per excluded record. Decisions are made by the reviewer.
4. **Stop rule.** Screening stops when **20** studies have passed full-text screening. The number of records screened to reach 20 is reported in the PRISMA diagram. Because the 20 studies are a random sample of eligible studies, the shares in Table 2 estimate how common each practice is.
5. **Snowballing and the reference tables of Ibrahimov et al. (2026)** are used only as a completeness check (how many eligible studies they find that the search missed). Studies found this way are reported but not added to the audit sample, so that the sample stays random.
6. **Consistency check.** A random 10 % of title/abstract decisions are re-screened by the reviewer one week later; agreement is reported.

## 8. Update

The searches are re-run on the day before submission (planned 10 December 2026). Only records new since 23 November are screened. Both dates are reported.

## 9. Changes

| Date | Change | Why |
| --- | --- | --- |
| 2026-12-06 | §7: random screening order with a stop at 20 full-text inclusions replaces the proposed sampling rule (up to 30, all 2024–2026 plus a random sample); snowballing becomes a completeness check; AI-assisted title/abstract screening stated | time available before the submission deadline; keeps the audit sample random. Decided before any full-text decision |
| 2026-12-06 | §8: update search moved to 10 December 2026 | new submission date |
| 2026-12-06 | §2: pointer to `criteria.md` with pre-decided borderline cases | consistent full-text decisions |
| 2026-12-27 | §3, §7.5: snowballing was not carried out; the completeness check against the reference tables of Ibrahimov et al. (2026) was done on 28 Dec 2026: of 37 studies, 2 eligible (both found by the search), 25 not eligible, 9 not assessable (no full text), 1 not identifiable (wrong reference in the review) | recorded after screening and coding |
| 2026-12-27 | §7.6: 31 of 521 title/abstract decisions (6 %) were re-screened instead of 10 % (52); positions 1–31 of the planned random sample | recorded after the re-screen |
| 2026-12-27 | §8: the update search was not run; all counts refer to the searches of 23 November 2026 | recorded after screening |
