"""Runs matched ordinary/profiled benchmark processes and prints time ratios.

Cold measurements are paired at each N; warm comparisons pair whole shared
batches. Raw results, commands, logs, and pair order are retained alongside a
text summary. A ratio of 1 means unchanged time; no subtraction is applied.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from collections.abc import Generator
from dataclasses import asdict, dataclass, replace
from itertools import product
from pathlib import Path
import random
from statistics import mean, median
import subprocess
import sys
import time
from typing import TypeAlias

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from cli import SweepSettings, sweep_argument_parser
from core import RunSettings, StreamSeed
from json_io import (
    JsonObject, create_result_directory, read_json, relative_path, write_json,
)
from sweep import benchmark_command, load_settings


@dataclass
class Execution:
    """Records one completed subprocess, possibly covering multiple Ns."""

    profile: bool
    command: list[str]
    wall_s: float
    log: Path
    results: dict[int, Path]


@dataclass
class Pair:
    """Retains matched settings and subprocesses in their execution order."""

    device: str
    warmup_streams: int
    seed: StreamSeed
    sample: int
    executions: list[Execution]


@dataclass
class Ratios:
    """Keeps one repeat's workload times and query latency ratios."""

    ordinary_s: float
    profiled_s: float
    queries: dict[int, float]

    @property
    def workload(self) -> float:
        """Returns the profiled/ordinary elapsed-time factor."""
        return self.profiled_s / self.ordinary_s


WorkloadGroups: TypeAlias = dict[tuple[str, int, str, int], list[Ratios]]
CommandGroups: TypeAlias = dict[tuple[str, int, str, tuple[int, ...]], list[float]]


def parse_arguments() -> argparse.Namespace:
    """Adds reproducible pair ordering to the ordinary sweep selectors."""
    parser = sweep_argument_parser(include_profile=False)
    parser.description = __doc__
    parser.add_argument("--order-seed", type=int, default=0,
                        help="Seed for ordering ordinary/profiled pairs")
    return parser.parse_args()


def pair_orders(samples: int, rng: random.Random) -> list[bool]:
    """Balances which arm runs first, then shuffles that repeat schedule."""
    order = [False, True] * (samples // 2)
    if samples % 2:
        order.append(rng.choice([False, True]))
    rng.shuffle(order)
    return order


def run_command(command: list[str], log: Path) -> float:
    """Times a subprocess and points failures to its retained console log."""
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w", encoding="utf-8") as console:
        start = time.perf_counter()
        try:
            subprocess.run(command, stdout=console, stderr=subprocess.STDOUT,
                           check=True)
        except subprocess.CalledProcessError as error:
            raise RuntimeError(f"Benchmark failed; see {log}") from error
        elapsed = time.perf_counter() - start
    return elapsed


def run_execution(
    settings: RunSettings, counts: list[int], directory: Path,
) -> Execution:
    """Runs one arm and retains all per-N result paths from its process."""
    count = counts[0]
    output = directory / ("baseline.json" if count == 1 else f"n{count}.json")
    settings = replace(settings, output=output)
    command = benchmark_command(
        settings, counts if settings.warmup_streams > 0 else None,
    )
    log = output.with_suffix(".log")
    elapsed = run_command(command, log)
    results = {
        count: (output if count == counts[0]
                else output.with_name(f"n{count}.json"))
        for count in counts
    }
    return Execution(settings.profile, command, elapsed, log, results)


def run_pair(
    settings: RunSettings, counts: list[int], directory: Path, first: bool,
) -> Pair:
    """Runs adjacent arms, using each arm's own cold N=1 reference."""
    executions = []
    count = counts[0]
    for profile in (first, not first):
        arm = directory / ("on" if profile else "off")
        reference = (
            arm / "baseline.json"
            if settings.warmup_streams == 0 and count != 1 else None
        )
        measured = replace(settings, connections=count, profile=profile,
                           baseline_json=reference)
        print(f"  {'on' if profile else 'off'}: N={counts}", flush=True)
        executions.append(run_execution(measured, counts, arm))
    return Pair(settings.device, settings.warmup_streams, settings.seed,
                settings.sample, executions)


def run_pairs(
    run: RunSettings, sweep: SweepSettings, root: Path, rng: random.Random,
) -> Generator[Pair, None, None]:
    """Yields cold pairs or whole warm-batch pairs using the sweep lifecycle."""
    counts = [1] + sorted(set(sweep.connections) - {1})
    for device, warmup, seed in product(
        sweep.devices, sweep.warmup_streams, sweep.seeds,
    ):
        for sample, first in enumerate(pair_orders(sweep.samples, rng), start=1):
            settings = replace(run, device=device, warmup_streams=warmup,
                               seed=seed, sample=sample)
            directory = (root / device / f"warmup-{warmup}" / f"seed-{seed}"
                         / f"sample-{sample:02d}")
            print(f"{device} warmup={warmup} order={seed} sample={sample}",
                  flush=True)
            for measured_counts in ([counts] if warmup > 0
                                    else [[count] for count in counts]):
                yield run_pair(settings, measured_counts, directory, first)


def pair_document(pair: Pair, root: Path) -> dict[str, object]:
    """Records actual commands, process durations, and portable result paths."""
    return {
        "device": pair.device, "warmup_streams": pair.warmup_streams,
        "seed": pair.seed, "sample": pair.sample,
        "executions": [
            {
                "profile": execution.profile, "command": execution.command,
                "wall_s": execution.wall_s,
                "log": relative_path(execution.log, root),
                "results": {str(count): relative_path(path, root)
                            for count, path in execution.results.items()},
            }
            for execution in pair.executions
        ],
    }


def mean_query_latencies(result: JsonObject) -> dict[int, float]:
    """Averages each query's latency across streams in one run."""
    latencies: dict[int, list[float]] = defaultdict(list)
    for stream in result["streams"]:
        for query, latency in stream["query_latencies_s"].items():
            latencies[int(query)].append(latency)
    return {query: mean(values) for query, values in latencies.items()}


def query_ratios(ordinary: JsonObject, profiled: JsonObject) -> dict[int, float]:
    """Divides the profiled and ordinary mean query latencies within a pair."""
    ordinary_means = mean_query_latencies(ordinary)
    profiled_means = mean_query_latencies(profiled)
    return {
        query: profiled_means[query] / latency
        for query, latency in ordinary_means.items()
    }


def ratio_text(values: list[float]) -> str:
    """Formats the median and observed range without clipping ratios below 1."""
    return (f"{median(values):.4f}x "
            f"[min {min(values):.4f}x, max {max(values):.4f}x]")


def collect_ratios(pairs: list[Pair]) -> tuple[WorkloadGroups, CommandGroups]:
    """Groups independent paired repeats, keeping process and N scopes apart."""
    workloads: WorkloadGroups = defaultdict(list)
    commands: CommandGroups = defaultdict(list)
    for pair in pairs:
        arms = {execution.profile: execution for execution in pair.executions}
        off, on = arms[False], arms[True]
        condition = (pair.device, pair.warmup_streams, str(pair.seed))
        commands[(*condition, tuple(off.results))].append(on.wall_s / off.wall_s)
        for count, path in off.results.items():
            ordinary = read_json(path)
            profiled = read_json(on.results[count])
            workloads[(*condition, count)].append(Ratios(
                ordinary["elapsed_s"], profiled["elapsed_s"],
                query_ratios(ordinary, profiled),
            ))
    return workloads, commands


def summarize(pairs: list[Pair]) -> str:
    """Builds a text report using pair-level ratios before aggregation."""
    workloads, commands = collect_ratios(pairs)
    lines = ["Profiled / ordinary time ratios (1.0000x = unchanged)",
             "Query ratios divide mean stream latencies within each pair.",
             "Ranges describe observed paired repeats, not confidence intervals."]
    for (device, warmup, seed, count), repeats in sorted(workloads.items()):
        lines.extend([
            "", f"{device} warmup={warmup} order={seed} N={count} "
            f"({len(repeats)} pairs)",
            f"  Workload: {ratio_text([repeat.workload for repeat in repeats])}",
            f"  Median seconds: off={median([r.ordinary_s for r in repeats]):.6f}, "
            f"on={median([r.profiled_s for r in repeats]):.6f}",
        ])
        for query in sorted(repeats[0].queries):
            values = [repeat.queries[query] for repeat in repeats]
            lines.append(f"  Q{query:02d} latency: {ratio_text(values)}")
    lines.extend(["", "Full command time ratios (including setup/export):"])
    for (device, warmup, seed, counts), values in sorted(commands.items()):
        lines.append(f"  {device} warmup={warmup} order={seed} N={list(counts)}: "
                     f"{ratio_text(values)}")
    return "\n".join(lines) + "\n"


def main() -> None:
    """Runs selected pairs and saves only a text summary plus raw provenance."""
    args = parse_arguments()
    run, sweep = load_settings(args)
    root = create_result_directory(sweep.output, "profiling-overhead").resolve()
    settings = {"config": str(args.config.resolve()), "run": asdict(run),
                "sweep": asdict(sweep), "order_seed": args.order_seed}
    write_json(root / "settings.json", settings)
    pairs = []
    for pair in run_pairs(run, sweep, root, random.Random(args.order_seed)):
        pairs.append(pair)
        write_json(root / "pairs.json", {
            "pairs": [pair_document(item, root) for item in pairs],
        })
    report = summarize(pairs)
    (root / "summary.txt").write_text(report, encoding="utf-8")
    print(report, end="")
    print(f"Results: {root}")


if __name__ == "__main__":
    main()
