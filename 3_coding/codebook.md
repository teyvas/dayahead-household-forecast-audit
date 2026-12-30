# Codebook — audit of day-ahead household load forecasting studies

Version 1.2 (16 December 2026; v1.1 13 December 2026; v1.0 frozen 9 December 2026; draft 0.1 of 25 November 2026). Review: *How Day-Ahead Household Load Forecasts Are Evaluated* (F. Tursunov).

**Status: FROZEN (v1.2, 16 Dec 2026).** Changes only through the change log below. Originally: check every definition against Ibrahimov et al. (2026), Sect. 2.3.4 (pp. 41–42) and Hewamalage et al. (2023) before coding. You may change definitions while coding the first 3 studies (planned 30 Nov 2026); after that the codebook is frozen. Log every change below with its date.

## General rules

1. One row per included study. If a study is also published as a preprint or an extended version, code the most complete version (the others are E7 at screening).
2. Code what the paper **reports**, not what the authors probably did. Not stated = `unclear` (or `none` for `significance_test`, `no` for yes/no columns where the absence is the finding: `statistical_baseline`, `scale_free_metric`, `mape_used`, `cost_reported`, `missing_data_reported`; `not-stated` for `multistep_strategy`).
3. Code the **day-ahead** results. If a study reports several horizons, code the setting of its day-ahead results.
4. Every non-obvious code gets a page or table in `page_evidence`, format `column:p5` or `column:Table 3`, separated by `; `.
5. Several values in one text cell: separate with `; `. Never use a comma inside a cell.
6. Use only the values listed here; the spreadsheet drop-downs contain the same lists.

## Columns

### `id`

rec_id of the study (e.g. R0053); the Zotero key is added at write-up. One row per included study.

Example: `example2025day`

### `year`

Publication year (version you read).

Example: `2025`

### `venue_type`

Where the version you read was published.

Allowed values: `journal`, `conference`, `chapter`, `preprint`

Example: `journal`

### `dataset`

Dataset name(s); separate several with '; '. Private data: 'private (country)'.

Example: `REFIT`

### `data_open`

yes = every dataset used for the main results is publicly downloadable.

Allowed values: `yes`, `no`, `unclear`

Example: `yes`

### `n_households`

Number of single households whose forecasts are evaluated. Not stated: leave empty, explain in notes.

Example: `20`

### `resolution`

Time step of the forecast (not of the raw data).

Allowed values: `1min`, `5min`, `10min`, `15min`, `30min`, `1h`, `other`, `unclear`

Example: `1h`

### `horizon`

next-day-fixed-origin = forecast issued once a day for the next day; rolling-24h = 24 h ahead from every time step; multi-horizon = day-ahead reported among other horizons.

Allowed values: `next-day-fixed-origin`, `rolling-24h`, `multi-horizon-incl-24h`, `unclear`

Example: `next-day-fixed-origin`

### `multistep_strategy`

How the 24 forecast steps are produced (Ibrahimov et al. 2026, R5, p. 42). direct = one output or one model per step; recursive = a one-step model fed its own predictions; joint = one model outputs the whole 24-value vector or sequence (e.g. seq2seq, multi-output ridge). Not described = not-stated.

Allowed values: `direct`, `recursive`, `joint`, `not-stated`

Example: `joint`

### `input_window`

History the model sees, e.g. 168h or 7d. Not stated: write unclear.

Example: `168h`

### `model_families`

Families of the proposed and compared models, from the vocabulary on sheet 'codes', separated by '; '.

Example: `tree; RNN`

### `training_regime`

Ibrahimov et al. 2026, R23 (p. 42). global = one model trained on many households; per-household = a separate model for each household; both = the paper compares the two. Not clear from the text = unclear.

Allowed values: `global`, `per-household`, `both`, `unclear`

Example: `global`

### `naive_baseline`

STRONGEST naive baseline in the comparison: persistence-ensemble > seasonal-168 > seasonal-24 > last-value > other. none = no naive baseline at all.

Allowed values: `none`, `last-value`, `seasonal-24`, `seasonal-168`, `persistence-ensemble`, `other`

Example: `seasonal-24`

### `statistical_baseline`

yes = at least one statistical baseline (ARIMA/SARIMA, ETS, linear or ridge regression on lags).

Allowed values: `yes`, `no`

Example: `no`

### `gain_reference_baseline`

Baseline against which the paper states its HEADLINE improvement (abstract or conclusion). seasonal = seasonal naive or persistence ensemble; naive = last value.

Allowed values: `naive`, `seasonal`, `statistical`, `ML`, `deep`, `none-stated`, `unclear`

Example: `deep`

### `metrics`

All point and probabilistic metrics reported, separated by '; ', e.g. MAE; RMSE; MAPE.

Example: `MAE; RMSE; MAPE`

### `scale_free_metric`

yes = MASE, NRMSE, nMAE, CV(RMSE), a skill score, R2 or another error-based metric comparable across households of different size. MAPE does not count; correlation, cosine similarity and other agreement measures that ignore error size do not count (v1.2).

Allowed values: `yes`, `no`

Example: `no`

### `mape_used`

yes = MAPE or sMAPE reported for single-household series.

Allowed values: `yes`, `no`

Example: `yes`

### `split`

How train and test are separated in time. chronological = test strictly after training; rolling-origin = repeated chronological splits; random / cross-validation = shuffled.

Allowed values: `chronological`, `rolling-origin`, `random`, `cross-validation`, `unclear`

Example: `chronological`

### `test_length`

Length of the test period, e.g. 3 months, 1 year. Not stated: unclear.

Example: `2 months`

### `per_household_results`

yes = errors reported per household or as a distribution across households (median, IQR, box plot), not only one pooled number.

Allowed values: `yes`, `no`, `unclear`

Example: `no`

### `significance_test`

Statistical test of the difference between forecasts. Not mentioned = none.

Allowed values: `none`, `Diebold-Mariano`, `other`

Example: `none`

### `scaling_fit_on_train_only`

yes = normalisation fitted on training data only; not-applicable = no scaling used.

Allowed values: `yes`, `no`, `unclear`, `not-applicable`

Example: `unclear`

### `missing_data_reported`

Ibrahimov et al. 2026, R22 (p. 42). yes = the paper states how missing values were handled (imputation method, removal of days or households, filtering rule). Not mentioned = no.

Allowed values: `yes`, `no`

Example: `no`

### `probabilistic_eval`

point-only = no probabilistic forecast; proper-score = CRPS, pinball/quantile loss, log score; other-score = probabilistic forecast judged only by coverage, width or point metrics.

Allowed values: `point-only`, `proper-score`, `other-score`

Example: `point-only`

### `weather_inputs`

actual = observed weather used as input (optimistic); forecast = weather forecasts.

Allowed values: `none`, `actual`, `forecast`, `unclear`

Example: `actual`

### `cost_reported`

yes = model size, training time or inference time reported.

Allowed values: `yes`, `no`

Example: `no`

### `code_available`

yes = public link to the code that produces the results.

Allowed values: `yes`, `no`, `on-request`

Example: `no`

### `page_evidence`

Where each non-obvious code comes from: column:page or table, separated by '; '.

Example: `split:p4; naive_baseline:Table 3; scaling:not stated`

### `notes`

Anything unusual; why a cell is unclear.

Example: `Test period is summer only`

### `coded_on`

Date you coded this row (YYYY-MM-DD). Used to pick studies for the blind re-coding one week later.

Example: `2026-11-30`

## Vocabulary for `model_families`

| Value | Covers |
| --- | --- |
| naive | rule-based baselines |
| statistical | ARIMA, ETS, regression |
| tree | random forest, XGBoost, LightGBM |
| shallow-NN | MLP, ELM, SVR |
| RNN | LSTM, GRU |
| CNN | 1D-CNN, TCN |
| transformer | Transformer, Informer, PatchTST |
| TSFM | pretrained time-series foundation model, zero-shot or fine-tuned |
| GNN | graph neural network |
| hybrid | decomposition + model, ensembles of families |
| other | anything else; name it in notes |

## Mapping to Table 2 of the paper

| Table 2 row | Yes | No | Unclear / N/A |
| --- | --- | --- | --- |
| Any naive or persistence baseline | `naive_baseline` ≠ none | none | — |
| Seasonal-naive or persistence-ensemble baseline | seasonal-24, seasonal-168, persistence-ensemble | other values | — |
| Headline gain against such a baseline | `gain_reference_baseline` = seasonal | naive, statistical, ML, deep, none-stated | unclear |
| Scale-free error | `scale_free_metric` = yes | no | — |
| MAPE on single households | `mape_used` = yes | no | — |
| Chronological split | chronological, rolling-origin | random, cross-validation | unclear |
| Scaling fitted on training data only | yes | no | unclear / N/A: not-applicable |
| Horizon strategy and look-back window stated | `horizon` ≠ unclear and `input_window` ≠ unclear | — | either unclear |
| Multi-step strategy stated | direct, recursive, joint | not-stated | — |
| Training regime stated | global, per-household, both | — | unclear |
| Missing-data handling reported | `missing_data_reported` = yes | no | — |
| Per-household results | yes | no | unclear |
| Significance test | Diebold-Mariano, other | none | — |
| Probabilistic forecasts with a proper score | proper-score | other-score | N/A: point-only |
| Model size or latency | `cost_reported` = yes | no | — |
| Open data | `data_open` = yes | no | unclear |
| Code published | `code_available` = yes | no, on-request | — |

## Reliability check

(v1.0) The reviewer codes 5 randomly chosen studies (numpy default_rng(20261209): R0053, R0461, R0485, R0847, R1106) blind, before seeing the AI-assisted draft codes; agreement with the drafts = matching cells / compared cells over the 20 list columns (100 cells). Disagreements are resolved by the reviewer against page_evidence. (Draft 0.1 planned a same-coder re-code after one week; replaced because the drafts are AI-assisted.) Report it in Sect. 2.5 of the paper, with the columns where codes disagreed.

### v1.1 scope of verification (13 Dec 2026)

Key columns, verified by the reviewer for all 20 studies and blind-coded for the 5 blind-set studies: `naive_baseline`, `gain_reference_baseline`, `split`, `per_household_results`, `significance_test`, `metrics` (from which `mape_used` and `scale_free_metric` follow). Agreement on the blind set = matching cells / compared cells over these 7 columns (35 cells); percent agreement and the list of disagreements are reported, no kappa (too few cells). All other columns stay AI-extracted drafts, reported in a separate supplementary table marked as not independently verified.

## Change log

| Date | Change | Why |
| --- | --- | --- |
| 2026-11-25 | Draft created from the instructions doc, sect. 7 | — |
| 2026-12-06 | Added `multistep_strategy`, `training_regime`, `missing_data_reported` (before any study was coded) | cover Ibrahimov R5, R22, R23 |
| 2026-12-09 | v1.0 frozen before coding; `id` = rec_id; reliability check = reviewer blind-codes 5 studies vs AI-assisted drafts | coding is AI-assisted, so an inter-rater check replaces the same-coder re-code |
| 2026-12-13 | v1.1: reliability check and reviewer verification limited to 7 key columns (see 'v1.1 scope of verification'); other columns reported as AI-extracted | time constraints before the 15 Dec deadline; recorded before the blind coding was compared |
| 2026-12-16 | v1.2: `scale_free_metric` definition clarified: R2 (= 1 - MSE/variance) counts, correlation-type measures do not; applied to all 20 rows (R0053 yes, R0847 yes) | ambiguity found in the blind-set comparison (R0053); made AFTER the comparison, reported as such |
