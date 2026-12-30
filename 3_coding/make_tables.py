"""Rebuild Table 2 and Table S1 of the paper from coding.xlsx.

Rules: codebook.md, section "Mapping to Table 2 of the paper" (v1.2).
Usage:  python make_tables.py            -> prints both tables, writes table2_rebuilt.csv
        python make_tables.py --check    -> also compares with table2_draft.csv and
                                            table2_sensitivity_R1862.csv
"""
import sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent

def yes_no_unclear(series, yes, no, unclear=()):
    s = series.astype(str).str.strip()
    out = pd.Series("other", index=s.index)
    out[s.isin(yes)] = "yes"
    out[s.isin(no)] = "no"
    out[s.isin(unclear)] = "unclear_or_na"
    if (out == "other").any():
        bad = sorted(s[out == "other"].unique())
        raise ValueError(f"{series.name}: values not covered by the mapping: {bad}")
    return out

def rows(d):
    naive = d["naive_baseline"].astype(str)
    hw = pd.Series("yes", index=d.index)
    hw[(d["horizon"].astype(str) == "unclear") | (d["input_window"].astype(str) == "unclear")] = "unclear_or_na"
    any_naive = pd.Series("yes", index=d.index); any_naive[naive == "none"] = "no"
    seas = pd.Series("no", index=d.index); seas[naive.isin(["seasonal-24", "seasonal-168", "persistence-ensemble"])] = "yes"
    return [
        ("Table 2", "Any naive or persistence baseline", any_naive),
        ("Table 2", "Seasonal-naive or persistence-ensemble baseline", seas),
        ("Table 2", "Headline gain stated against a seasonal baseline",
         yes_no_unclear(d["gain_reference_baseline"], ["seasonal"], ["naive", "statistical", "ML", "deep", "none-stated"], ["unclear"])),
        ("Table 2", "Scale-free error metric (MASE, NRMSE, skill score, R2)", yes_no_unclear(d["scale_free_metric"], ["yes"], ["no"])),
        ("Table 2", "MAPE reported for single households", yes_no_unclear(d["mape_used"], ["yes"], ["no"])),
        ("Table 2", "Chronological or rolling-origin split",
         yes_no_unclear(d["split"], ["chronological", "rolling-origin"], ["random", "cross-validation"], ["unclear"])),
        ("Table 2", "Per-household results or their distribution", yes_no_unclear(d["per_household_results"], ["yes"], ["no"], ["unclear"])),
        ("Table 2", "Statistical significance test", yes_no_unclear(d["significance_test"], ["Diebold-Mariano", "other"], ["none"])),
        ("Table S1", "Scaling fitted on training data only",
         yes_no_unclear(d["scaling_fit_on_train_only"], ["yes"], ["no"], ["unclear", "not-applicable"])),
        ("Table S1", "Horizon set-up and look-back window stated", hw),
        ("Table S1", "Multi-step strategy stated", yes_no_unclear(d["multistep_strategy"], ["direct", "recursive", "joint"], ["not-stated"])),
        ("Table S1", "Training regime stated", yes_no_unclear(d["training_regime"], ["global", "per-household", "both"], [], ["unclear"])),
        ("Table S1", "Missing-data handling reported", yes_no_unclear(d["missing_data_reported"], ["yes"], ["no"])),
        ("Table S1", "Probabilistic forecast scored with a proper score",
         yes_no_unclear(d["probabilistic_eval"], ["proper-score"], ["other-score"], ["point-only"])),
        ("Table S1", "Model size or computing time reported", yes_no_unclear(d["cost_reported"], ["yes"], ["no"])),
        ("Table S1", "All data publicly available", yes_no_unclear(d["data_open"], ["yes"], ["no"], ["unclear"])),
        ("Table S1", "Code published", yes_no_unclear(d["code_available"], ["yes"], ["no", "on-request"])),
    ]

def build(d):
    out = []
    for table, item, s in rows(d):
        c = s.value_counts()
        out.append(dict(table=table, item=item, yes=int(c.get("yes", 0)), no=int(c.get("no", 0)),
                        unclear_or_na=int(c.get("unclear_or_na", 0)), n=len(s)))
    return pd.DataFrame(out)

if __name__ == "__main__":
    d = pd.read_excel(HERE / "coding.xlsx", sheet_name="coding")
    d = d[d["id"].notna()]
    t = build(d)
    print(t.to_string(index=False))
    t.to_csv(HERE / "table2_rebuilt.csv", index=False)
    if "--check" in sys.argv:
        ref = pd.read_csv(HERE / "table2_draft.csv")
        same = t[["yes", "no", "unclear_or_na", "n"]].equals(ref[["yes", "no", "unclear_or_na", "n"]])
        print("\nmatches table2_draft.csv:", same)
        t19 = build(d[d["id"] != "R1862"])
        sens = pd.read_csv(HERE / "table2_sensitivity_R1862.csv")
        same19 = list(t19[t19["table"] == "Table 2"]["yes"]) == list(sens["yes_n19_without_R1862"])
        print("matches table2_sensitivity_R1862.csv (n = 19):", same19)
