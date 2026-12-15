"""Plots the mean share of base-table scan time for each TPC-H query."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

# Use the benchmark's plotting helpers when invoked directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from device import Device
from json_io import JsonObject, read_json
from plot import FloatArray, draw_estimates, format_query_axes
from profiling.compare_queries.plot_shares import bootstrap_interval, figure_title


SCAN_FAMILY = "Base-table scans"


def scan_estimates(
    query_ids: list[int],
    summaries: dict[str, dict[str, float | None]],
    samples: list[dict[str, dict[str, float]]],
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Returns per-query means and bounds from the timed runs for each query."""
    means = np.full(len(query_ids), np.nan)
    lower, upper = means.copy(), means.copy()
    for index, query_id in enumerate(query_ids):
        query = str(query_id)
        share = summaries.get(query, {}).get(SCAN_FAMILY)
        if share is None:
            continue
        means[index] = share
        timed_runs = [sample for sample in samples if query in sample]
        interval = bootstrap_interval(timed_runs, [query], [SCAN_FAMILY])
        if interval is not None:
            low, high = interval
            lower[index], upper[index] = low[0], high[0]
    return means, lower, upper


def plot_scan_shares(document: JsonObject, output: Path) -> None:
    """Draws CPU and GPU estimates side by side within each query."""
    summaries = document["query_percentages"]
    samples = document.get("sample_query_percentages", {})
    query_ids = sorted({
        int(query) for queries in summaries.values() for query in queries
    })
    series = {}
    for device in Device:
        estimates = scan_estimates(
            query_ids, summaries.get(device.value, {}), samples.get(device.value, []),
        )
        if np.isnan(estimates[0]).all():
            raise ValueError(f"Expected timed scan shares for {device.name}")
        series[device] = estimates

    figure, axes = plt.subplots(figsize=(16, 5), layout="constrained")
    has_intervals = False
    spacing = 0.8 / len(series)
    for index, (device, (means, lower, upper)) in enumerate(series.items()):
        offset = (index - (len(series) - 1) / 2) * spacing
        positions = np.arange(len(query_ids)) + offset
        if np.isnan(lower).all():
            bounds = (None, None)
        else:
            bounds = (lower, upper)
            has_intervals = True
        draw_estimates(
            axes, device.name, positions, means, *bounds, connected=False,
        )
    format_query_axes(
        axes, query_ids, "Base-table scan share of recorded operator time", len(series),
    )
    axes.set_xlabel("TPC-H query")
    axes.set_ylim(-2, 102)
    axes.yaxis.set_major_formatter(PercentFormatter(100))
    title = figure_title(document, has_intervals, "Base-table scan share by query")
    figure.suptitle(title)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=180)
    plt.close(figure)


def main() -> None:
    """Reads the profiling comparison JSON and saves the per-query figure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Exported operator-shares JSON")
    parser.add_argument(
        "--output", type=Path, help="PNG path (default: beside the JSON)",
    )
    args = parser.parse_args()
    source = args.source.resolve()
    output = (args.output or source.with_name(f"{source.stem}-scans-by-query.png")).resolve()
    try:
        plot_scan_shares(read_json(source), output)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"plot_scan_shares.py: {error}\n")
    print(f"Plot saved to {output}")


if __name__ == "__main__":
    main()
