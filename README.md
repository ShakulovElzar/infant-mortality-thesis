# Death before Age One among U.S. Live Births

Code, analysis plan and results of a Bachelor's thesis (University of Messina, L-31, Data Analysis).

**Data.** CDC/NCHS linked birth/infant death cohort files, birth cohorts 2016–2023: 29.9 million resident births and 166,367 infant deaths.

**Questions**

1. How well does information known before delivery predict death before age one?
2. How strongly are five maternal factors associated with infant death?
3. How well does a U.S. gestational-week score predict deaths in England and Wales after local updating? (Exploratory)

## Main results

| | Result |
|---|---|
| Prediction before delivery (test births 2022–2023) | PR-AUC 0.038 against a base rate of 0.0055; ROC-AUC 0.739 |
| Same, without three items that depend on pregnancy length | PR-AUC 0.030 |
| Deaths among the 10% of births with the highest predicted risk | 37.5% (random choice: 10%) |
| Adjusted risk ratios (95% CI), single births | diabetes 1.84 (1.74–1.95), smoking 1.68 (1.62–1.74), BMI ≥ 40 1.53 (1.50–1.56), hypertension 1.50 (1.45–1.54), interval under 6 months 1.22 (1.18–1.26) |

The risk ratios are associations. A negative-control outcome suggests that those of smoking and of the short interval are partly due to social confounding.

## Where to find things

| Path | Content |
|---|---|
| `main.ipynb` | Overview of the main results in chapter order; runs in seconds |
| `InfantMortalityThesis/notebooks/` | All analysis code, stored with its outputs |
| `InfantMortalityThesis/reports/` | Result tables (CSV) and figures |
| `InfantMortalityThesis/plan/` | Analysis plan with its change log, and the five causal diagrams |
| `InfantMortalityThesis/reference/` | CDC benchmark counts and field descriptions |
| `InfantMortalityThesis/thesis/` | LaTeX source of the thesis |
| `InfantMortalityThesis/SOURCES.md`, `DOWNLOADS.md` | Data sources and SHA-256 checksums |

| Notebook | Step |
|---|---|
| `functions` | Parser for the CDC record layouts, used by the others |
| `00_data_build` | Fixed-width files to Parquet |
| `01_benchmark` | Comparison with the counts published by CDC |
| `02_table1` | Description of the births |
| `03_prediction` | Part 1: prediction models |
| `04_association` | Part 2: adjusted risk ratios |
| `05_checks` | All pass/fail checks in one table |
| `06_extra_research` | Post-hoc: causes of death, recording bias, stillbirths, mediation, decision curves |
| `07_at_birth` | Post-hoc: prediction at birth, program view, comparison with published risk ratios |
| `08_international` | Part 3 (post-hoc), Compare US and England and Wales mortality, test a weekly score and check the Swedish BMI pattern. Run after 00 and 04 with the [ONS workbooks](InfantMortalityThesis/SOURCES.md#ons-birth-cohorts-for-part-3) or view saved results. |

## How to run

1. Install Python 3.12 and the packages: `pip install -r requirements.lock`.
2. Register the kernel: `python -m ipykernel install --user --name infant-mortality`.
3. Run `jupyter lab` from the root of the repository and open `main.ipynb`. It needs no raw data.
4. To repeat the full analysis, download the files listed in [SOURCES.md](InfantMortalityThesis/SOURCES.md) to `InfantMortalityThesis/data/`. Then run notebooks `00`–`04` and `06`–`08` in order with `REBUILD = True` where available. Run `05_checks` last. This takes several hours; 16 GB of memory was enough.

The raw CDC files and all tables with one row per birth are not in this repository. They are public and can be downloaded from NCHS.

## International comparison (exploratory)

Notebook 08 uses a separate score based on gestational week. The [international chapter](InfantMortalityThesis/thesis/chapters/05_international.tex) explains the population restrictions, local updates and Swedish comparison. The ONS tables lack the joint inputs for the original prediction models.

In England and Wales, an intercept update predicted 2,756 deaths against 2,751 observed. An additional slope reduced absolute group error by 77% despite a larger total error. Both updates used 2021 births and the same 2022–2023 evaluation cohorts.

The eight tables use the prefix `reports/part3_`. The two charts are in `reports/figures/`. Use the default mode to read saved results. A rebuild needs the cohort Parquet files, the ONS workbooks and the Part 2 reports. The notebook includes the published Swedish counts.
