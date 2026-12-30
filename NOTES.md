# Notes: deviations, caveats and data remarks

Everything that differs from the plan, limits a result or needs a word of
explanation is collected here, with the file that records it.

## Deviations from the protocol

| Planned | Done | Recorded in |
| --- | --- | --- |
| Stop at 30 full-text inclusions | Stop at 20 (decided 6 Dec 2026, before any full-text decision) | protocol §9 |
| Re-screen 10 % (52 records) of title/abstract decisions | 31 records (6 %), positions 1–31 of the drawn sample | protocol §9 |
| Update search before submission | Not run; all counts refer to the searches of 23 Nov 2026 | protocol §9 |
| Snowballing as a completeness check | Not done | protocol §3, §9 |
| Scopus, Web of Science, IEEE Xplore, Google Scholar | Not searched | protocol §3 |
| Reviewer verifies every coded column | Verification limited to 7 key columns (codebook v1.1, 13 Dec 2026); other columns reported as not independently verified | codebook change log |
| REFIT: hour valid if reading count ≥ 90 % of an estimated rate | Hour valid if ≥ 54 of its 60 minutes have a reading (sampling is irregular, 1–14 s) | notebook, section 0 |
| REFIT: ≥ 180 training origins for every series | 120 for sums of homes only, set after per-home results were seen | notebook, section 0 |

## Caveats on results

- **R1862** (Gajowniczek & Ząbkowski 2017) may forecast one step ahead despite
  stating a 24-hour horizon. It is kept; without it no Table 2 row changes by
  more than one study (`3_coding/table2_sensitivity_R1862.csv`).
- **Full text** could not be obtained for 105 of the 200 reports pursued
  (52.5 %), so the sample represents accessible studies.
- Most full-text exclusions (57 of 75) concern the horizon: next-hour or
  one-step forecasts, no stated horizon, or regression without a forecast origin.
- **Completeness check:** of 37 studies in Tables 8–16 of Ibrahimov et al.
  (2026), 2 were eligible and both had been found; 25 were not eligible; 9 could
  not be assessed without the full text (`unclear`, code E5); 1 could not be
  identified because the review cites a video-deblurring paper for it
  (Zhang et al. 2018, marked E8). Every study the search missed lacks a
  household or forecasting term in its title.
- **REFIT:** 6 of 20 homes were excluded for short histories; the middle
  aggregation level has only two groups of five homes; the ridge penalty chose
  the largest grid value (1000) in 13 of 14 homes, and the grid was not widened
  after the test results were seen.

## Data

- The REFIT data are not included. The complete cleaned release (20 homes) is
  at the University of Strathclyde under CC BY 4.0; Zenodo record 5063428 holds
  only six homes. Instructions: `4_refit_experiment/data/README.md`.
- Full texts of the screened papers are not included (copyright); DOIs and
  links are in the screening sheet.
