"""Prints paired KvikIO/io_uring time factors for the six N=1 repetitions.

Uses only ordinary benchmark JSON files. Ratios are calculated within each
pair before taking the median and observed minimum/maximum across pairs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import median
from typing import Any


def read_result(path: Path) -> dict[str, Any]:
    """Reads one ordinary benchmark result."""
    return json.loads(path.read_text(encoding="utf-8"))


def report(label: str, ratios: list[float]) -> None:
    """Prints one row without clamping factors below one."""
    print(f"{label:<10} {median(ratios):8.3f} "
          f"{min(ratios):8.3f} {max(ratios):8.3f}")


def summarize(directory: Path) -> None:
    """Summarizes the complete workload and all 22 queries."""
    pairs = [
        (read_result(directory / f"io_uring-{sample}.json"),
         read_result(directory / f"kvikio-{sample}.json"))
        for sample in range(1, 7)
    ]
    print("Runtime factor: KvikIO / io_uring; 1 = equal, >1 = KvikIO slower")
    print(f"{'Workload':<10} {'Median':>8} {'Min':>8} {'Max':>8}")
    # Pair first: a ratio of backend medians would be a different statistic.
    report("All 22", [k["elapsed_s"] / u["elapsed_s"] for u, k in pairs])
    for query in range(1, 23):
        report(f"Q{query}", [
            k["streams"][0]["query_latencies_s"][str(query)]
            / u["streams"][0]["query_latencies_s"][str(query)]
            for u, k in pairs
        ])


def main() -> None:
    """Reads the directory containing the six original filename pairs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    summarize(args.directory)


if __name__ == "__main__":
    main()
