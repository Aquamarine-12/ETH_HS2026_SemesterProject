"""Ranks archived query latencies and summarizes separate CPU and GPU profiles.

The ranking uses ordinary N=1 results for one specified order and warmup count.
Operator summaries describe each engine's own timing metric and link to plans.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# Use the benchmark's modules when invoked directly from any directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from profiling.compare_queries.latencies import load_runs, rank_queries
from profiling.compare_queries.profiles import load_capture
from profiling.compare_queries.report import print_report


def parse_seed(value: str) -> str | int:
    """Normalizes a named stream order or numeric shuffle seed."""
    try:
        return int(value)
    except ValueError:
        return value.upper()


def parse_arguments() -> argparse.Namespace:
    """Reads the exact comparison scenario and optional profile inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path, help="Sweep index.json")
    parser.add_argument(
        "--seed", type=parse_seed, required=True,
        help="Query order (ASC, DESC, ASC-DESC, or integer shuffle seed)",
    )
    parser.add_argument(
        "--warmup-streams", type=int, required=True,
        help="Exact warmup stream count (0 for cold cache)",
    )
    parser.add_argument("--profiles", type=Path, nargs="+", default=[],
                        help="Profiled benchmark result JSON files")
    parser.add_argument(
        "--top", type=int, default=3, help="Manual review shortlist size",
    )
    args = parser.parse_args()
    if args.top < 0:
        parser.error("--top must be nonnegative")
    return args


def main() -> None:
    """Reads the selected scenario and prints a reproducible Markdown report."""
    args = parse_arguments()
    index = args.index.resolve()
    try:
        groups = load_runs(index, args.seed, args.warmup_streams)
        ranked = rank_queries(groups)
        captures = [
            load_capture(path, groups, args.seed, args.warmup_streams)
            for path in dict.fromkeys(profile.resolve() for profile in args.profiles)
        ]
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"compare.py: {error}")

    print_report(
        index, groups, ranked, captures, args.top,
        seed=args.seed, warmup_streams=args.warmup_streams,
    )


if __name__ == "__main__":
    main()
