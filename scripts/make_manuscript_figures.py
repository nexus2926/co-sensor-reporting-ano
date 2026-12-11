"""Recreate the two manuscript panels from the frozen policy metrics."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
import pandas as pd

CITIES = ["Antwerp", "Oslo", "Zagreb"]
METADATA = {"CreationDate": None, "ModDate": None}


def observed_tradeoffs(metrics, output):
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.85))
    row_order = [(d, c) for d in ("temporal", "held_out_city") for c in CITIES]
    labels = [f"{c}, {'temporal' if d == 'temporal' else 'transfer'}" for d, c in row_order]
    y = np.arange(len(row_order))[::-1]
    values = metrics.loc[metrics["scenario"].eq("observed_availability")]
    for ax, column, label in zip(
        axes, ("coverage", "excess_risk"), ("Coverage (%)", "Released errors >0.15 ppm (%)")
    ):
        for policy, marker, color, name in (
            ("fallback", "o", "#5c6870", "Ungated"),
            ("gated", "^", "#087b67", "Gated"),
        ):
            series = values.loc[values["policy"].eq(policy)].set_index(["design", "test_city"])
            ax.scatter(100 * series.loc[row_order, column].to_numpy(), y, marker=marker,
                       facecolor="white" if policy == "fallback" else color, edgecolor=color,
                       s=42, label=name, zorder=3)
        ax.set(xlabel=label, yticks=y)
        ax.grid(axis="x", alpha=.25)
        ax.spines[["top", "right", "left"]].set_visible(False)
    axes[0].set(yticklabels=labels, xlim=(92, 100))
    axes[1].set(yticklabels=[], xlim=(0, 17))
    axes[1].axvline(10, ls=":", color="#53616e", lw=1)
    axes[1].legend(frameon=False, loc="lower right", fontsize=8)
    fig.subplots_adjust(left=.25, right=.97, bottom=.17, top=.96, wspace=.22)
    fig.savefig(output / "figure_01_observed_tradeoffs.pdf", metadata=METADATA)
    plt.close(fig)


def reportable_coverage(metrics, output):
    fig, ax = plt.subplots(figsize=(7.4, 3.45))
    scenarios = ["observed_co_unavailable", "co_dropout_6h", "device_outage_6h", "device_outage_24h"]
    labels = ["Observed\nCO gaps", "Simulated CO-only\noutage (6 h)",
              "Simulated full-device\noutage (6 h)", "Simulated full-device\noutage (24 h)"]
    chosen = metrics.loc[metrics["design"].eq("held_out_city") & metrics["policy"].eq("gated")]
    x = np.arange(len(scenarios))
    for idx, (city, color, hatch) in enumerate(zip(CITIES, ["#4f6879", "#258579", "#8f5e30"], ["", "//", ".."])):
        values = chosen.loc[chosen["test_city"].eq(city)].set_index("scenario").loc[scenarios, "coverage"]
        percent = 100 * values.to_numpy()
        offset = (idx - 1) * .22
        ax.bar(x + offset, percent, width=.2, color=color, label=city, hatch=hatch,
               edgecolor="#233342", linewidth=.35)
        ax.annotate(f"{percent[0]:.1f}", (x[0] + offset, percent[0] + 2), ha="center", fontsize=8)
    ax.set(xticks=x, xticklabels=labels, ylim=(0, 106), ylabel="Reportable coverage (%)")
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=.23)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper right", frameon=False, ncol=3, fontsize=9, bbox_to_anchor=(1.02, 1.15))
    fig.subplots_adjust(left=.10, right=.98, bottom=.19, top=.84)
    fig.savefig(output / "figure_02_reportable_coverage.pdf", metadata=METADATA)
    plt.close(fig)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("metrics_csv", type=Path)
    cli.add_argument("output_dir", type=Path)
    args = cli.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(args.metrics_csv)
    primary = data.loc[data["tolerance_ppm"].eq(.15)]
    plt.rcParams["pdf.fonttype"] = 42
    observed_tradeoffs(primary, args.output_dir)
    reportable_coverage(primary, args.output_dir)


if __name__ == "__main__":
    main()
