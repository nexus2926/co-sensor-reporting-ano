# Output catalogue

## Baseline tables

| Prefix | Contents |
| --- | --- |
| 01 | Source file inventory, city and eligibility |
| 02 | Device-level parsing and reference diagnostics |
| 03 | Hourly coverage by city and campaign |
| 04 | Fit, validation and test windows with split support |
| 05 | Observed missing-channel episodes |
| 06 | Main policy metrics for each city, design, scenario, policy and tolerance |
| 07 | Absolute errors on matched affected device-hours |
| 08 | Paired differences and site-time block intervals for the gated and ungated policies |
| 09 | Candidate and joint validation thresholds |
| 10 | Risk–coverage response to threshold offsets |
| 11 | Counts of reporting actions |
| 12 | Synthetic fault exposure and repetitions |
| 13 | Metrics for individual fault repetitions |
| 14 | Exploratory grouped attribution comparison |
| 15 | Training fault sensitivity |
| 16 | Counts of estimates without available reference labels |
| 17 | Site-hour calibration points under observed inputs |
| 18 | Metrics in the first three hours after simulated faults |

## Row-level records

The complete archive provides `results/baseline/data/hourly_assembled.csv` with one row per device, campaign and UTC hour. `row_id` joins each row to its entries in the six prediction files. A prediction row's key within a file is `row_id, scenario, repeat`. `Ref.CO_ppm` is the shared CO reference label. Missing predictions indicate that an estimate was unavailable or withheld, depending on the corresponding action column.

`coverage` is the weighted released share among reference-labeled eligible rows. `excess_risk` is the weighted fraction of released absolute errors above the engineering tolerance. `excess_per_eligible` uses all eligible labeled observations as its denominator. Device rows in an eligible site-hour share a total weight of one. `high_coverage` is the released share in the high-CO subset defined from the training reference distribution. Empty estimates and intervals can occur when there are no releases or insufficient temporal support.

## Reference-quality sensitivity

| File | Contents |
| --- | --- |
| `Oslo_screened_site_hours.csv` | Ten screened site-hours with aggregate reference values |
| `oslo_minute_audit.csv` | Minute summaries for two device-file copies per site-hour |
| `Primary_metrics_reference_sensitivity.csv` | Original versus screened estimates of main metrics at 0.15 ppm |
| `Paired_effects_reference_sensitivity.csv` | Paired effects and intervals after screening |
| `Antwerp_unscreened_matched_input_control.csv` | Full-hourly-input control for held-out Antwerp |
| `cross_run_comparison.txt` | Per-file agreement and maximum numeric differences across the two full runs |
