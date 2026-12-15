"""Plots mean operator-family shares from a comparison report's JSON."""

from __future__ import annotations

import argparse
from pathlib import Path
from statistics import mean
import sys

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

# Reuse the benchmark's shared utilities when invoked directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from device import Device
from json_io import JsonObject, read_json


plt.switch_backend("Agg")


def device_means(
    queries: dict[str, dict[str, float | None]], families: list[str], device: Device,
) -> tuple[list[float], int]:
    """Averages complete query shares with equal weight per query."""
    rows = [
        [value for family in families if (value := shares.get(family)) is not None]
        for shares in queries.values()
    ]
    complete = [row for row in rows if len(row) == len(families)]
    if not complete:
        raise ValueError(f"Expected timed operator shares for {device.name}")
    return [mean(values) for values in zip(*complete)], len(complete)


def plot_shares(document: JsonObject, output: Path) -> None:
    """Draws one group of family bars for CPU and one for GPU."""
    families = document["families"]
    percentages = document["query_percentages"]
    scenario = document["scenario"]
    figure, axes = plt.subplots(figsize=(12, 5.5), layout="constrained")
    colors = [plt.get_cmap("tab10")(index) for index in range(len(families))]
    centers = []
    labels = []
    for index, device in enumerate(Device):
        means, count = device_means(percentages.get(device.value, {}), families, device)
        start = index * (len(families) + 2)
        bars = axes.bar(
            range(start, start + len(families)), means, width=0.8, color=colors,
        )
        centers.append(start + (len(families) - 1) / 2)
        labels.append(f"{device.name} ({count} queries)")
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

    warmup = scenario["warmup_streams"]
    cache = "cold cache" if warmup == 0 else f"warm cache ({warmup} warmup streams)"
    hardware = " | ".join(
        f"{device.name} {model}" for device in Device
        if (model := document.get(f"{device.value}_model"))
    )
    figure.suptitle(
        "Operator-family shares by device\n"
        f"TPC-H · N={scenario['connections']} · order {scenario['seed']} · {cache} "
        f"· GPU I/O {document.get('gpu_io_backend') or 'unknown'}"
        + (f"\n{hardware}" if hardware else "")
    )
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
