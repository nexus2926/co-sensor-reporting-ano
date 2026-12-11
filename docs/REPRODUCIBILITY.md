# Reproducibility

## Baseline

The frozen baseline uses 84 eligible device files, 197,665 assembled device-hours and six evaluated splits. The attached manifest records the input checksum, seed, tolerances, support thresholds, fault design and principal Python package versions. The clean notebook preserves the preprocessing, models, split logic, evaluation and figure code from the executed analysis. It clears old notebook output and metadata and uses neutral file paths. The frozen result CSVs retain the original numerical values and formatting. PDF sanitization removes document metadata.

Use `requirements.txt` and a Python 3.13 environment to match the archived Kaggle versions. The command-line runner runs the notebook cells in sequence. A ZIP input is checked against the published MD5. The notebook can also read an extracted directory, with the original archive checksum unavailable in that mode.

The independent validator runs on the **complete archive** or any unpacked full ZIP produced by the notebook. It checks the catalogue and fold boundaries, verifies prediction joins to source labels, and recomputes 900 policy-summary rows for this snapshot. Different supported software versions can give small floating-point or fitted-tree differences. The supplied summary and prediction CSVs retain the Kaggle run.

## Reference-quality replay

Create a separate Python 3.12 environment and install `requirements-audit.txt` to reproduce the audited software stack. The replay reads the exported hourly table and can fit models and thresholds without the original minute archive.

```sh
python -m pip install -r requirements-audit.txt
python scripts/reference_sensitivity.py notebooks/co_sensor_reporting.ipynb results/baseline runs/reference_quality
python scripts/reference_sensitivity.py notebooks/co_sensor_reporting.ipynb results/baseline runs/reference_quality --control
```

The first command after installation masks the ten screened Oslo labels. The control keeps the same hourly table and all labels and reruns the held-out Antwerp comparison. To inspect the source minutes, use the published ZIP as well.

```sh
python scripts/check_oslo_minutes.py path/to/senseurcity_data_v03.zip results/baseline runs/reference_quality/oslo_minute_audit.csv
```

## Publication panels

Regenerate both panels in vector PDF from the frozen baseline summary.

```sh
python scripts/make_manuscript_figures.py results/baseline/tables/06_policy_metrics.csv runs/manuscript_figures
```

Figure 1 plots coverage and exceedance risk under observed inputs. Figure 2 shows held-out-city coverage during real CO-channel gaps, simulated six-hour CO-only outage and simulated six- and 24-hour whole-device outages.
