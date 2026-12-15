"""Plots mean operator-family shares from a comparison report's JSON."""

from __future__ import annotations

import argparse
from pathlib import Path
from statistics import mean
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter
from numpy.typing import NDArray

# Reuse the benchmark's shared utilities when invoked directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from device import Device
from json_io import JsonObject, read_json


plt.switch_backend("Agg")


def device_means(
    queries: dict[str, dict[str, float | None]], families: list[str], device: Device,
) -> tuple[list[float], list[str]]:
    """Averages complete query shares with equal weight per query."""
    complete = {}
    for query, shares in queries.items():
        row = [value for family in families if (value := shares.get(family)) is not None]
        if len(row) == len(families):
            complete[query] = row
    if not complete:
        raise ValueError(f"Expected timed operator shares for {device.name}")
    means = [mean(values) for values in zip(*complete.values())]
    return means, list(complete)


def bootstrap_interval(
    samples: list[dict[str, dict[str, float]]], queries: list[str], families: list[str],
) -> tuple[NDArray[np.float64], NDArray[np.float64]] | None:
    """Bootstraps whole runs with a fixed set of queries."""
    query_set = set(queries)
    if len(samples) < 2 or any(query_set - sample.keys() for sample in samples):
        return None
    # The complete query set has equal weight within each run. Resample rows
    # so queries and families from the same run stay together.
    per_run = np.array([
        [mean(sample[query][family] for query in queries) for family in families]
        for sample in samples
    ])
    rng = np.random.default_rng(0)
    indices = rng.integers(0, len(per_run), size=(10000, len(per_run)))
    distribution = per_run[indices].mean(axis=1)
    low, high = np.percentile(distribution, [2.5, 97.5], axis=0)
    return low, high


def figure_title(
    document: JsonObject,
    has_intervals: bool,
    title: str = "Operator-family shares by device",
) -> str:
    """Labels the scenario, hardware, and confidence intervals."""
    scenario = document["scenario"]
    warmup = scenario["warmup_streams"]
    cache = "cold cache" if warmup == 0 else f"warm cache ({warmup} warmup streams)"
    hardware = " | ".join(
        f"{device.name} {model}" for device in Device
        if (model := document.get(f"{device.value}_model"))
    )
    lines = [
        title,
        f"TPC-H · N={scenario['connections']} · order {scenario['seed']} · {cache} "
        f"· GPU I/O {document.get('gpu_io_backend') or 'unknown'}",
    ]
    if hardware:
        lines.append(hardware)
    if has_intervals:
        lines.append("95% bootstrap CIs across runs")
    return "\n".join(lines)


def plot_shares(document: JsonObject, output: Path) -> None:
    """Draws one group of family bars for CPU and one for GPU."""
    families = document["families"]
    percentages = document["query_percentages"]
    samples_by_device = document.get("sample_query_percentages", {})
    figure, axes = plt.subplots(figsize=(12, 5.5), layout="constrained")
    colors = [plt.get_cmap("tab10")(index) for index in range(len(families))]
    centers = []
    labels = []
    has_intervals = False
    for index, device in enumerate(Device):
        means, queries = device_means(percentages.get(device.value, {}), families, device)
        samples = [sample for sample in samples_by_device.get(device.value, []) if sample]
        start = index * (len(families) + 2)
        positions = range(start, start + len(families))
        bars = axes.bar(positions, means, width=0.8, color=colors)
        centers.append(start + (len(families) - 1) / 2)
        label = f"{device.name} ({len(queries)} queries"
        interval = bootstrap_interval(samples, queries, families)
        if interval is not None:
            low, high = interval
            axes.vlines(positions, low, high, color="black", linewidth=1)
            axes.plot(positions, low, "_", positions, high, "_", color="black")
            has_intervals = True
            label += f", {len(samples)} runs"
        labels.append(label + ")")
        if index == 0:
            axes.legend(
                bars, families, ncols=3, fontsize=8,
                loc="upper center", bbox_to_anchor=(0.5, -0.13),
            )
    axes.set_xticks(centers, labels)
    axes.set_ylim(0, 100)
    axes.set_ylabel("Mean share of recorded operator time")
    axes.yaxis.set_major_formatter(PercentFormatter(100))
    axes.set_axisbelow(True)
    axes.grid(axis="y", alpha=0.2)

    figure.suptitle(figure_title(document, has_intervals))
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=180)
    plt.close(figure)


def main() -> None:
    """Reads the exported JSON and saves the bar chart."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Exported operator-shares JSON")
    parser.add_argument("--output", type=Path, help="PNG path (default: beside the JSON)")
    args = parser.parse_args()
    source = args.source.resolve()
    output = (args.output or source.with_suffix(".png")).resolve()
    try:
        plot_shares(read_json(source), output)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"plot_shares.py: {error}\n")
    print(f"Plot saved to {output}")


if __name__ == "__main__":
    main()
