# How day-ahead household load forecasts are evaluated: data and code

Supplementary material for the preprint *How Day-Ahead Household Load Forecasts
Are Evaluated: A Structured Review and a Reproducible Baseline Study*
(F. Tursunov, 2026).

- Preprint: TODO (Preprints.org link and DOI after posting)

The material covers the whole study: search, screening, coding of the 20
included studies, the reliability checks and the baseline experiment on the
REFIT dataset. Every number in the paper can be traced to a file here.

## Structure

| Folder | Contents |
|---|---|
| (root) | `README.md`, `AI_USE.md` (use of AI), `NOTES.md` (deviations and caveats), licences, `CITATION.cff` |
| `1_search/` | Search script (`run_search.py`) with tests, search protocol v1.1, search log, precision sample, the 2,135 de-duplicated records, a short report of the identification stage, and the completeness check against Tables 8–16 of Ibrahimov et al. (2026) (`reference_check_ibrahimov_tables8-16.xlsx`) |
| `2_screening/` | Eligibility criteria (v1.1), the screening sheet with every title/abstract and full-text decision (random order, seed 20261123), the full-text queue, screening results with PRISMA counts, and the blind re-screen of 31 records with its agreement file |
| `3_coding/` | Codebook (v1.2), `make_tables.py` (rebuilds Tables 2 and S1), coding sheet for the 20 included studies with page evidence (`coding.xlsx`), the author's blind coding of five studies (`coding_blind_FT.xlsx`), the AI drafts for those five sealed before comparison, the agreement file, Table 2 and its sensitivity check |
| `4_refit_experiment/` | Notebook of the baseline study, its requirements, results (CSV, `summary.json`) and figures; `archive/` holds the notebook version before the changes logged in its section 0 |

## Reproducing the results

**Search.** `cd 1_search && pip install requests && python run_search.py --email <your e-mail>`
re-runs the three API searches and the de-duplication (results change as the
indexes grow; the run of 23 November 2026 is in `records_deduplicated_2026-11-23.csv`).

**Screening and coding.** The decisions are in the sheets themselves.
`python 3_coding/make_tables.py --check` rebuilds Table 2 and Table S1 from
`coding.xlsx` with the mapping rules of `codebook.md` and confirms that the
counts match the paper (`table2_draft.csv`) and the sensitivity check without
R1862 (`table2_sensitivity_R1862.csv`). Requires `pandas` and `openpyxl`.

**Reliability.** The sealed drafts `3_coding/_claude_blind5_drafts_SEALED.json`
have SHA-256
`76f90812f8a540fae98e2a56fc98645fc5bfa33093ca240bb7590071a426ee0c`,
the value recorded before the author's blind codes were compared with them.

**REFIT experiment.** See `4_refit_experiment/README.md`: download the REFIT
data into `4_refit_experiment/data/CLEAN_REFIT_081116`, install the
requirements and run the notebook. A full run takes a few minutes.

## Not included

- **REFIT data** (about 6.5 GB, CC BY 4.0): download from the University of
  Strathclyde, see `4_refit_experiment/data/README.md`.
- **Full texts of the screened papers**: they are copyrighted; DOIs and links
  are in the screening sheet.

## Use of AI tools, deviations and caveats

- `AI_USE.md`: what the AI assistant did at each stage and where it shows in the files.
- `NOTES.md`: deviations from the protocol, caveats on the results, data remarks.

## Licence

- Code (`run_search.py`, `tests/`, `make_tables.py`, the notebook code): MIT, see `LICENSE`.
- Data, sheets, figures and documents: CC BY 4.0, see `LICENSE-DATA`.

## Citation

See `CITATION.cff`. Please also cite the REFIT dataset: Murray, D., Stankovic,
L. and Stankovic, V. (2017), An electrical load measurements dataset of United
Kingdom households from a two-year longitudinal study, *Scientific Data* 4,
160122, doi:10.1038/sdata.2016.122.
