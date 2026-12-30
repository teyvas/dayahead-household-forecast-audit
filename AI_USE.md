# Use of AI tools

This file is the single account of how an AI assistant was used in this study.
The other files in the repository point here instead of repeating it.

**Tool:** Claude (Anthropic), used through claude.ai, November–December 2026.
**Responsibility:** the author (F. Tursunov) decided or checked every screening
decision and every code reported in Table 2 of the paper, and is responsible for
all content. The AI is not an author.

## What the AI did, stage by stage

| Stage | AI assistant | Author | Where it shows in the files |
| --- | --- | --- | --- |
| Search (23 Nov 2026) | Ran the API searches with the protocol's strings, de-duplicated the records, wrote `run_search.py` and its tests, and judged the 60-record yield sample by title | Set the protocol, the questions and the criteria | `1_search/`; the judgements in `03_precision_sample.csv` are the AI's |
| Title/abstract screening (positions 1–521) | Proposed a decision with a note for each record, from the title and the OpenAlex abstract | Checked the decisions | `2_screening/screening_sheet_final.csv`: notes that start with `[AI-assisted]` |
| Full-text screening | Read the retrieved full texts against `criteria.md` v1.1 and suggested a decision, an exclusion code and page evidence | Decided every record; on 9 Dec 2026 reviewed all suggestions and accepted them, except R0717 (own decision E2); empty `ft_reason` cells were then filled from `ai_code` on the author's instruction | `2_screening/audit_fulltext_queue_2026-12-05.xlsx`: columns `ai_suggestion`, `ai_code`, `ai_evidence` |
| Blind re-screen (16 Dec 2026) | Drew the sample, kept the original decisions hidden and computed agreement | Re-screened 31 records without seeing the original decisions | `2_screening/rescreen_*` |
| Coding of the 20 studies | Drafted all codes with page evidence; for the 5 blind-set studies sealed its drafts on 13 Dec 2026 before comparison (SHA-256 `76f90812f8a540fae98e2a56fc98645fc5bfa33093ca240bb7590071a426ee0c`); filled the non-key columns of those 5 rows from the sealed drafts | Blind-coded 5 studies on the key columns; checked the key columns of the 15 drafts against the cited pages (90 values, none changed); resolved the 4 disagreements | `3_coding/coding.xlsx` (colour legend on its README sheet), `coding_blind_FT.xlsx`, `_claude_blind5_drafts_SEALED.json`, `blind_agreement_2026-12-16.csv` |
| Tables | Computed Table 2, Table S1 and the sensitivity check; wrote `make_tables.py` | — | `3_coding/` |
| Completeness check (27–28 Dec 2026) | Extracted the 38 rows of Tables 8–16 of Ibrahimov et al. (2026), matched them with the search records and suggested eligibility from the review's table only | Decided eligibility for all 37 studies | `1_search/reference_check_ibrahimov_tables8-16.xlsx`: `ai_*` columns (AI) vs `author_*` columns (author) |
| REFIT experiment | Wrote the notebook, ran it on the author's computer, made the figures, logged the changes and checked that the re-downloaded data were byte-identical | Agreed the design and every logged change | `4_refit_experiment/`; decisions and changes in section 0 of the notebook |
| Paper | Drafted the Methods, Limitations and AI statement | Wrote the remaining text | Sect. 2.6 of the paper |

## Agreement with the AI suggestions

These figures show how often the author kept a suggestion. They are **not**
independent reliability estimates, because the author saw the suggestion first.

- Full text: 196 of 197 decisions agreed with the suggestion (99.5 %); the one
  difference is R0717.
- Coding: 90 checked key-column values of the 15 drafted studies, none changed.

The independent checks are the blind re-screen (31 records, 77.4 % agreement,
Cohen's κ = 0.54) and the blind coding of 5 studies (25 of 29 cells agree).

## Rules fixed in the frozen study documents

The protocol (`1_search/01_search_protocol_v1.1.md`, §7.2), the criteria
(`2_screening/criteria.md`) and the codebook (`3_coding/codebook.md`) also state
how AI suggestions were to be recorded and checked. They are kept as they were
frozen, so those sentences stay in place.
