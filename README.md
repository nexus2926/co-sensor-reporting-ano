# Reporting hourly carbon monoxide during low-cost sensor outages

This repository reproduces a retrospective study of hourly carbon monoxide reporting across Antwerp, Oslo and Zagreb. It compares ungated fallback with a policy that can switch among available estimates or withhold them. The evaluation includes actual channel gaps and simulated sensor faults in held-out campaigns and cities.

## Contents

| Location | Contents |
| --- | --- |
| [notebooks/](notebooks/) | Canonical Jupyter notebook for local and Kaggle execution |
| [scripts/](scripts/) | Command-line runner, independent result verification, publication figures and Oslo reference sensitivity |
| [results/baseline/](results/baseline/) | Frozen baseline manifest, tables and original figures |
| [results/reference_quality/](results/reference_quality/) | Oslo minute audit, screened replay and matched-input control |
| [results/manuscript_figures/](results/manuscript_figures/) | Two panels generated from the baseline policy table |
| [docs/OUTPUTS.md](docs/OUTPUTS.md) | Table index, prediction keys and error definitions |
| [docs/REFERENCE_QUALITY.md](docs/REFERENCE_QUALITY.md) | Scope of the reference-quality sensitivity and other qualifications |

The complete archive adds `results/baseline/data/` with the assembled device-hour records and six prediction tables. Those row-level files are distributed with the release archive. Summary CSVs and PDF plots are included in both editions.

## Verify and reproduce

From the extracted repository root, use Python 3.13 for the baseline environment. Create and activate a virtual environment, then install the recorded versions.

```sh
python -m pip install -r requirements.txt
python scripts/verify_checksums.py
```

From the **complete archive**, recompute all policy-summary rows from saved predictions.

```sh
python scripts/verify_results.py results/baseline
```

To run from the source data, download the 5.70 GB SensEURCity v3.0.0 file `senseurcity_data_v03.zip` from the [versioned dataset record](https://doi.org/10.5281/zenodo.17858205). Use the original ZIP to reproduce the recorded MD5 check.

```sh
python scripts/run_analysis.py --archive path/to/senseurcity_data_v03.zip --output runs/baseline
```

The runner writes `runs/baseline/co_sensor_reporting_full_Results.zip` and prints a timestamped run directory. A rerun can take substantially longer when it includes the download. The archived Kaggle run took about 58 minutes total, of which about 41 minutes were download and checksum. See the notebook for Kaggle steps and [the reproducibility notes](docs/REPRODUCIBILITY.md) for sensitivity and figure commands.

## Findings and scope

At the 0.15 ppm error tolerance, the gated rule released **0.2–10.0%** of reference-labeled observations during actual CO gaps. In held-out cities it released **97.5–100%** when only the CO channel was masked for six hours. Coverage remained low during real gaps after the Oslo reference-quality screen. The apparent large effect of gating in the Antwerp simulation was sensitive to those Oslo reference hours.

Archived quality flags can use centered time windows. The analysis evaluates retrospective reporting conditions. The 0.15 ppm tolerance is an engineering benchmark. The Oslo screen is exploratory, and the origin of the reference episodes remains unconfirmed.

## Data citation

Hourly outputs and audit tables are derived from SensEURCity v3.0.0. Read the source attribution and reuse notes before redistribution. [Data provenance](docs/DATA_PROVENANCE.md)
