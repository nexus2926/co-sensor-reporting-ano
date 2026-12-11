"""Re-run primary reporting metrics with extreme Oslo reference labels masked.

Usage: python reference_sensitivity.py NOTEBOOK.ipynb RESULTS_DIR OUTPUT_DIR [--control]
Requires NumPy, pandas, scikit-learn, Matplotlib and threadpoolctl.
The supplied notebook and unpacked results are read-only inputs.
"""
import ast
import json
import sys
from pathlib import Path

notebook, bundle, output = map(Path, sys.argv[1:4])
control = "--control" in sys.argv[4:]
output.mkdir(parents=True, exist_ok=True)
cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
scope = {"__name__": "__main__"}
configuration = ast.parse("".join(cells[2]["source"]))
# Load the notebook imports and design constants without re-downloading data.
config_nodes = []
for node in configuration.body:
    if isinstance(node, ast.Assign) and any(isinstance(p, ast.Name) and p.id == "ON_KAGGLE" for p in node.targets):
        break
    config_nodes.append(node)
exec(compile(ast.Module(body=config_nodes, type_ignores=[]), str(notebook), "exec"), scope)
for cell in (6, 8, 10):
    tree = ast.parse("".join(cells[cell]["source"]))
    if cell == 10:
        tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    exec(compile(tree, f"{notebook}:cell{cell}", "exec"), scope)
pd, np = scope["pd"], scope["np"]
ref, co, tolerance = scope["REF"], scope["CO"], scope["PRIMARY_TOLERANCE_PPM"]
scope["threadpool_limits"](limits=4)
hourly = pd.read_csv(bundle / "data/hourly_assembled.csv", parse_dates=["hour"], dtype={"device": str})
previous = pd.read_csv(bundle / "tables/06_policy_metrics.csv")

# Preserve the original chronological fold boundaries and all covariates.
# The 2 ppm screen is a post hoc sensitivity choice, not a validity criterion.
suspect = hourly["city"].eq("Oslo") & hourly[ref].gt(2)
keys = hourly.loc[suspect, ["city", "campaign", "hour", ref, "reference_contributing_device_files"]]
if not control:
    keys.drop_duplicates().sort_values("hour").to_csv(output / "Oslo_screened_site_hours.csv", index=False)
folds, _ = scope["make_folds"](hourly)
scenarios = {"observed_availability", "observed_co_unavailable", *scope["SCENARIOS"]}
rows, differences = [], []
for fold_number, (design, city, train, valid, test) in enumerate(folds):
    if control and (design, city) != ("held_out_city", "Antwerp"):
        continue
    source_iqr = train[co].quantile(.75) - train[co].quantile(.25)
    if not control:
        for frame in (train, valid, test):
            frame.loc[frame["city"].eq("Oslo") & frame[ref].gt(2), ref] = np.nan
    train, valid, test = map(scope["sort_episode"], (train, valid, test))
    models = scope["fit_models"](train)
    high = float(scope["ref_series"](train).quantile(scope["HIGH_CO_QUANTILE"]))
    validation = pd.concat([rec for rec, _ in scope["scenario_runs"](valid, models, tolerance, .5 * source_iqr, 11, 2)], ignore_index=True)
    rules = scope["threshold_fit"](validation, tolerance)
    del validation
    records = []
    for rec, _ in scope["scenario_runs"](test, models, tolerance, .5 * source_iqr, 29, scope["STRESS_REPEATS"]):
        if rec.empty or rec["scenario"].iloc[0] not in scenarios:
            continue
        records.append(rec)
        if rec["scenario"].iloc[0] == "observed_availability":
            records.append(rec.loc[rec["candidate_primary"].isna()].assign(scenario="observed_co_unavailable"))
    result = pd.concat(records, ignore_index=True)
    result["gated"], _ = scope["apply_gate"](result, rules)
    rng = np.random.default_rng(scope["SEED"] + fold_number)
    for scenario, group in result.groupby("scenario", sort=False):
        for policy in scope["POLICIES"]:
            row = scope["evaluate_slice"](group, policy, tolerance, high)
            rows.append(dict(design=design, test_city=city, scenario=scenario, policy=policy, **row))
        for effect in scope["bootstrap_comparison"](group, tolerance, rng):
            differences.append(dict(design=design, test_city=city, scenario=scenario, **effect))
    print(f"{design} {city} complete", flush=True)

keys = ["design", "test_city", "scenario", "policy"]
metrics = ["labeled_site_hours", "coverage", "mae_ppm", "rmse_ppm", "excess_risk", "excess_per_eligible", "high_coverage"]
previous = previous.loc[previous["tolerance_ppm"].eq(tolerance), keys + metrics]
replay = pd.DataFrame(rows)[keys + metrics]
if control:
    replay.to_csv(output / "Antwerp_unscreened_matched_input_control.csv", index=False, float_format="%.9g")
else:
    comparison = previous.merge(replay, on=keys, suffixes=("_original", "_screened"), validate="one_to_one")
    assert len(comparison) == len(replay) == len(previous)
    comparison.to_csv(output / "Primary_metrics_reference_sensitivity.csv", index=False, float_format="%.9g")
    pd.DataFrame(differences).to_csv(output / "Paired_effects_reference_sensitivity.csv", index=False, float_format="%.9g")
