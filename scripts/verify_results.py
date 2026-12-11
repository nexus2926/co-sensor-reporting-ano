"""Check a full results directory and recalculate metrics from saved predictions."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def verify(root):
    ref = "Ref.CO_ppm"
    tables = sorted((root / "tables").glob("*.csv"))
    figures = sorted((root / "figures").glob("*.pdf"))
    assert len(tables) == 18
    assert len(figures) >= 5
    for figure in figures:
        with figure.open("rb") as stream:
            assert stream.read(5) == b"%PDF-"

    def csv(path, **kwargs):
        return pd.read_csv(root / path, **kwargs)

    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["scope"] == "FULL STUDY"
    assert manifest["data"]["official_archive_verified"]
    print(json.dumps(manifest, indent=2))
    coverage = csv("tables/03_hourly_coverage.csv")
    splits = csv("tables/04_split_audit.csv")
    metrics = csv("tables/06_policy_metrics.csv")
    primary = manifest["settings"]["primary_tolerance_ppm"]
    selected = metrics.loc[metrics["tolerance_ppm"].eq(primary)]
    hourly_columns = ["row_id", "city", "site", "campaign", "device", "hour", ref, "CO_A4_P1"]
    hourly = csv("data/hourly_assembled.csv", usecols=hourly_columns).set_index("row_id", verify_integrity=True)
    assert len(hourly) == manifest["total_assembled_device_hours"]
    assert not hourly.duplicated(["city", "device", "campaign", "hour"]).any()
    assert coverage["device_hours"].sum() == len(hourly)
    assert coverage["devices"].max() <= hourly["device"].nunique()
    assert len(splits) == manifest["evaluated_splits"] + manifest["skipped_splits"]
    assert splits["status"].eq("evaluated").sum() == manifest["evaluated_splits"]
    print(coverage.to_string(index=False))
    print(splits.to_string(index=False))

    recomputed = 0
    for split in splits.itertuples():
        if split.status != "evaluated":
            continue
        file = f"data/predictions_{split.design}_{split.test_city.lower()}.csv"
        rows = csv(file)
        assert not rows.duplicated(["row_id", "scenario", "repeat"]).any()
        assert rows["city"].eq(split.test_city).all() and rows["campaign"].eq("second").all()
        assert pd.Timestamp(split.fit_last_hour) < pd.Timestamp(split.validation_first_hour)
        assert pd.Timestamp(split.validation_last_hour) < pd.Timestamp(split.test_first_hour)
        if split.design == "held_out_city":
            assert split.test_city not in split.fit_cities.split(",")
            assert split.test_city not in split.validation_cities.split(",")
        values = hourly.loc[rows["row_id"]]
        for field in ("city", "device", "site", "hour", "campaign", ref):
            pd.testing.assert_series_equal(rows[field], values[field].reset_index(drop=True), check_names=False)
        scenarios = dict(tuple(rows.groupby("scenario")))
        key = metrics.loc[metrics["design"].eq(split.design) & metrics["test_city"].eq(split.test_city)]
        assert set(key["scenario"]) == set(scenarios)
        for row in key.itertuples():
            scenario = scenarios[row.scenario]
            labeled = scenario.dropna(subset=[ref])
            assert len(scenario) == row.eligible_device_hours
            assert len(labeled) == row.labeled_device_hours
            assert labeled["hour"].nunique() == row.labeled_site_hours
            if labeled.empty:
                assert row.released_device_hours == 0 and np.isnan(row.mae_ppm)
                continue
            # Average device decisions within each site-hour, then weight hours equally.
            field = f"gated_ppm_{row.tolerance_ppm:.2f}" if row.policy == "gated" else row.policy
            available = labeled[field].notna()
            error = labeled[field] - labeled[ref]
            excessive = error.abs().gt(row.tolerance_ppm)
            high = labeled[ref].ge(row.high_co_train_q90_ppm)
            counts = labeled.assign(available=available, excessive=excessive,
                                    error_abs=error.abs().fillna(0), error_sq=error.pow(2).fillna(0),
                                    high=high, high_release=(high & available))
            by_hour = counts.groupby("hour")[["available", "excessive", "error_abs", "error_sq",
                                               "high", "high_release"]].mean().mean()
            fraction = by_hour["available"]
            assert int(available.sum()) == row.released_device_hours
            assert np.isclose(scenario[field].notna().mean(), row.release_all_device_hours_fraction, atol=2e-7)
            for expected, actual, field in [
                (row.coverage, fraction, "coverage"),
                (row.mae_ppm, by_hour.error_abs / fraction if fraction else np.nan, "MAE"),
                (row.rmse_ppm, (by_hour.error_sq / fraction) ** 0.5 if fraction else np.nan, "RMSE"),
                (row.excess_risk, by_hour.excessive / fraction if fraction else np.nan, "excess risk"),
                (row.excess_per_eligible, by_hour.excessive, "excess per eligible"),
                (row.high_coverage, by_hour.high_release / by_hour.high if by_hour.high else np.nan, "high coverage"),
            ]:
                assert np.isclose(expected, actual, atol=2e-7, equal_nan=True), (split.design, split.test_city, row.scenario, row.policy, field, expected, actual)
            recomputed += 1
    print(f"Independently checked {recomputed} policy metric rows across all three tolerances, plus coverage, fold boundaries, and prediction labels.")
    print(f"Bundle integrity verified with {len(figures)} PDF figures and {len(tables)} CSV tables.")
    observed = selected.loc[selected["scenario"].eq("observed_availability") &
                            selected["policy"].isin(["ridge", "primary_only", "fallback", "gated"])]
    print(observed[["design", "test_city", "policy", "coverage", "mae_ppm", "excess_risk", "high_coverage"]].to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results_dir", type=Path, help="Unpacked results directory containing manifest.json.")
    verify(parser.parse_args().results_dir)
