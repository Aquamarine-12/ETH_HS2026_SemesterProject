"""Ranks archived query latencies and summarizes separate CPU and GPU profiles.

The ranking uses ordinary results for one connection count, order, and warmup.
Operator summaries describe each engine's own timing metric and link to plans.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# Use the benchmark's modules when invoked directly from any directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from device import Device
from json_io import write_json
from profiling.compare_queries.inputs import resolve_manifest, selected_entries
from profiling.compare_queries.latencies import Scenario, load_runs, rank_queries
from profiling.compare_queries.profiles import load_capture
from profiling.compare_queries.report import render_report
from profiling.compare_queries.shares import shares_document, summarize_shares


def parse_seed(value: str) -> str | int:
    """Normalizes a named stream order or numeric shuffle seed."""
    try:
        return int(value)
    except ValueError:
        return value.upper()


def parse_arguments() -> argparse.Namespace:
    """Reads the exact comparison scenario and optional profile inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, help="Sweep or profiling experiment directory or manifest",
    )
    parser.add_argument(
        "--connections", type=int, required=True,
        help="Exact number of measured connections",
    )
    parser.add_argument(
        "--seed", type=parse_seed, required=True,
        help="Query order (ASC, DESC, ASC-DESC, or integer shuffle seed)",
    )
    parser.add_argument(
        "--warmup-streams", type=int, required=True,
        help="Exact warmup stream count (0 for cold cache)",
    )
    parser.add_argument(
        "--profiles", type=Path, nargs="+",
        help="Profiled result JSON files (overrides paired experiment profiles)",
    )
    parser.add_argument(
        "--top", type=int, default=3, help="Manual review shortlist size",
    )
    parser.add_argument(
        "--output", type=Path, help="Markdown report path (default: benchmark/results)",
    )
    args = parser.parse_args()
    if args.connections < 1:
        parser.error("--connections must be positive")
    if args.top < 0:
        parser.error("--top must be nonnegative")
    return args


def main() -> None:
    """Reads the selected scenario and saves a reproducible Markdown report."""
    args = parse_arguments()
    scenario = Scenario(args.connections, args.seed, args.warmup_streams)
    try:
        manifest = resolve_manifest(args.source)
        entries, profiles = selected_entries(manifest, scenario)
        groups = load_runs(manifest, scenario, entries)
        ranked = rank_queries(groups)
        captures = [
            load_capture(path, groups, scenario)
            for path in dict.fromkeys(
                profile.resolve() for profile in (args.profiles or profiles)
            )
        ]
        output = args.output or Path(__file__).resolve().parents[2] / "results" / (
            f"{manifest.parent.name}-n{scenario.connections}-"
            f"seed-{scenario.seed}-warmup-{scenario.warmup_streams}.md"
        )
        output = output.resolve()
        shares, samples = summarize_shares(captures)
        report = render_report(
            manifest, groups, ranked, captures, args.top, scenario, shares,
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        destination = output.with_name(f"{output.stem}-operator-shares.json")
        metadata = groups[Device.GPU][0].data
        write_json(destination, shares_document(shares, samples, scenario, metadata))
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"compare.py: {error}")

    print(f"Markdown saved to {output}")


if __name__ == "__main__":
    main()
