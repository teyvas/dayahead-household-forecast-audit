# Baseline-dependency experiment (REFIT)

Mini-experiment for RQ3 of the review preprint: how the conclusion "model X beats the baseline"
changes with the baseline, the metric, per-household testing and the number of summed households.

1. Download the REFIT cleaned dataset (archive `CLEAN_REFIT_081116`, 20 files `CLEAN_House*.csv`,
   about 6.5 GB unpacked; licence CC BY 4.0) from the University of Strathclyde repository,
   https://pureportal.strath.ac.uk/en/datasets/refit-electrical-load-measurements-cleaned/
   (doi:10.15129/9ab14b0e-19ac-4279-938f-27f643078cec), and unpack it into `data/CLEAN_REFIT_081116`.
   Zenodo record 5063428 is not enough: it holds only houses 1-5 and 11.
   Dataset paper to cite: Murray, Stankovic & Stankovic (2017), Scientific Data 4:160122,
   doi:10.1038/sdata.2016.122.
2. `pip install -r requirements.txt`
3. Open `baseline_dependency_refit.ipynb` and Run All. Outputs: `results/` (CSV, summary.json) and `figures/`.

Decisions fixed before the run are listed in section 0 of the notebook.
Use of AI in this experiment: `../AI_USE.md` in the published repository.
