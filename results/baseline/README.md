# Low-cost CO monitoring during sensor failures

Run scope: FULL STUDY.
Data: SensEURCity v3.0.0, https://doi.org/10.5281/zenodo.17858205. Dataset methods:
Van Poppel et al., Scientific Data (2023), https://doi.org/10.1038/s41597-023-02135-w.

## Primary endpoint
Estimate same-hour reference CO concentration in ppm. All predictors are AirSensEUR
channels. The reference instrument only supplies labels and evaluation strata.
Site-hours without any qualified reference measurement remain unlabeled. This is a retrospective, same-hour calibration
experiment. The 0.15 ppm primary tolerance, its 0.10/0.20 ppm sensitivities and the
10% empirical validation risk objective are study design choices. Regulatory
thresholds and alert performance are outside the endpoint.

## Input and splits
Co-location site and device campaign intervals come from metadata_dates.csv.
Only complete UTC clock-hour windows inside campaign bounds are analyzed. Each
channel and the reference must contribute at least 45 distinct minutes
to have an hourly value. Reference negatives are removed and logged. The single
label for a site-hour is the median of qualified copies of the co-located reference
across the co-located device files, including when a given device lost logging.
The assembled hourly data retain the count of qualifying label sources. Archived
per-channel quality flags are used when enabled. Some archive flags may be
derived retrospectively. Set USE_ARCHIVE_FLAGS=False for a raw-channel
sensitivity run and use a distinct RUN_LABEL. No interpolation or alignment using test reference values is performed.
Candidate eligibility uses current-hour inputs and preceding history after
applying the archive quality flags. Some flags use centered time windows.

First-campaign data are split chronologically at a cutoff based on paired
site-hour availability. A 24-hour gap precedes validation. The second campaign
is held out. The held-out-city design also excludes the target city from fitting
and validation. All devices sharing a reference site-hour stay together.
Only supported splits are evaluated. The CSV audit identifies missing splits.

## Models and stress tests
Training fits ridge on CO, temperature, and humidity with train-only medians.
Boosted trees use native missing-value handling for the full valid-CO model and
for the auxiliary fallback using the other gases and weather. Both training
and core metrics give each reference site-hour equal weight within a fold.
Carry-forward uses the last available primary estimate from the same
device/campaign for up to 3 hours, never the reference.
The ungated policy uses the first available primary/auxiliary/carry estimate.
The validation-gated policy can try the next candidate when a score fails.
It uses only candidate disagreement, missingness and elapsed time. It does
not receive the injected fault labels. Validation tuning uses an empirical
error-rate criterion. Test outcomes determine actual risk and availability.

Synthetic blocks are injected into qualifying sensor data without using reference
labels to choose their timing. Drift and step size are half the training raw-CO
IQR. This is a declared standardized stress, not an estimated physical drift
rate. Test policies share identical fault realizations, labels and timestamps.
Scenario tables report fault-affected device-hours. Observed availability has no
synthetic injection, and observed CO gaps are also reported as a subset. Post-
fault recovery is reported for the next three hours where data are available.
Training-only and combined stress are secondary analyses. Synthetic experiments
are controlled retrospective tests, and audit results are conditional on the
recorded reference and the eligible scenarios.

## Metrics
Coverage and excess-error risk are computed on recorded reference hours.
The tables also report release coverage among all device-hours, even where an
error cannot be observed. High CO uses the 90th percentile of each fold's
training reference series. The primary evidence includes three outcomes:
coverage, absolute error among released estimates, and excess errors per eligible
labeled hour. Exceedance metrics here refer to absolute residuals above the
engineering tolerance, not pollutant limit exceedances. Paired 95% intervals
resample 72-hour calendar blocks independently within each test
city and fold. The bootstrap preserves co-location and repeat dependence.
Intervals require at least eight nonempty blocks. Treat the intervals as
conditional on these campaigns and on the selected block length.

Grouped interventional Shapley values use the same test hours and the same
empirical training background for the baseline, drift and clean block refits.
Coalitions can break correlations between groups and values are model
attributions. No causal inference is made. Figure 06 is emitted when the
attribution support is adequate and Table 14 records the data used.

## Outputs
tables/01–05: input, hourly support, time/city splits and observed gap episodes.
tables/06–13: comparison metrics, matched stress, uncertainty, validation,
risk–coverage, actions, fault exposure and repeat variability.
tables/14–18: attribution, training fault sensitivity, missing-label counts,
calibration points and post-fault recovery.
data/: assembled hourly observations and source-row-linked evaluation estimates.
figures/: vector PDF plots. manifest.json: data provenance and settings.
A withhold-only rule can have zero coverage and blank conditional error.
Empty uncertainty cells indicate inadequate temporal support or no paired releases.
