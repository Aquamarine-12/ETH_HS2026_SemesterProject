"""Writes the Markdown ranking, operator summaries, and review links."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from statistics import mean

from device import Device

from .latencies import QueryLatency, Run, Scenario
from .profiles import FAMILIES, Capture


def file_link(path: Path, label: str | None = None) -> str:
    """Formats a path independently of the generated report's location."""
    return f"[{label or path}](<{path}>)"


def print_ranking(ranked: list[QueryLatency]) -> None:
    """Prints the ordinary-run query means and signed differences."""
    print("## Query latency ranking\n")
    print("For each query, average latency across streams within a run and then "
          "across runs. Values are in ms. Gaps are GPU mean minus CPU mean.\n")
    print("| Query | CPU | GPU | GPU − CPU |")
    print("| --- | ---: | ---: | ---: |")
    for row in ranked:
        print(f"| Q{row.query} | {row.cpu_ms:.2f} | {row.gpu_ms:.2f} "
              f"| {row.gap_ms:+.2f} |")
    print()


def family_rows(query: int, captures: list[Capture]) -> Iterator[str]:
    """Formats category means, raw names, and timing coverage for one query."""
    stream_groups = [
        [capture.queries.get((stream_id, query), {})
         for stream_id in range(capture.run.connections)]
        for capture in captures
    ]
    stream_count = sum(len(groups) for groups in stream_groups)
    for family in (*FAMILIES, "Unclassified"):
        runs = [
            [group[family] for group in groups if family in group]
            for groups in stream_groups
        ]
        names = sorted({name for rows in runs for row in rows for name in row.names})
        if not names:
            continue
        times = [
            [row.milliseconds for row in rows if row.milliseconds is not None]
            for rows in runs
        ]
        run_means = [mean(values) for values in times if values]
        duration = f"{mean(run_means):.3f}" if run_means else "—"
        native = ", ".join(f"`{name}`" for name in names)
        timed_streams = sum(len(values) for values in times)
        yield (
            f"| {family} | {native} | {duration} | {len(run_means)}/{len(captures)} "
            f"| {timed_streams}/{stream_count} |"
        )


def print_review(ranked: list[QueryLatency], captures: list[Capture]) -> None:
    """Links to the original artifacts for manual review of ranked queries."""
    print("## Manual review shortlist\n")
    print("Use CPU HTML and Quent to match tables, predicates, join keys, and "
          "input sizes where available. Follow pipeline dependencies and overlap "
          "before attributing a delay. Record findings in a separate review file.\n")
    for row in ranked:
        query = row.query
        print(f"### Q{query} ({row.gap_ms:+.2f} ms gap)\n")
        for capture in captures:
            device = capture.run.device
            result = file_link(capture.run.path, "profiled result")
            if device == Device.GPU:
                path = capture.directory / "quent"
                trace = (
                    file_link(path, "Quent trace") if path.is_dir()
                    else "Quent trace unavailable"
                )
                result += f" · {trace}"
            print(f"- {device.name} · {result}")
            for stream_id in range(capture.run.connections):
                if device == Device.CPU:
                    path = capture.stream_dir(stream_id) / f"q{query:02d}.html"
                    details = (
                        file_link(path, "CPU HTML") if path.is_file()
                        else "CPU HTML unavailable"
                    )
                else:
                    label = capture.labels.get((stream_id, query))
                    details = f"label `{label}`" if label else "label unavailable"
                if (stream_id, query) not in capture.queries:
                    details += " · measured operator data unavailable"
                print(f"  - Stream {stream_id} · {details}")
        print()


def print_operators(ranked: list[QueryLatency], captures: list[Capture]) -> None:
    """Prints within-engine averages for each query and supplied device."""
    print("## Operator family summaries\n")
    print("CPU times are cumulative worker milliseconds. GPU times sum recorded "
          "task Computing durations in milliseconds. Overlaps count for each "
          "worker or task, so totals can exceed query wall-clock latency.\n")
    print("For each query and family, average timed streams within each run, "
          "then average the run means. The coverage columns show timed runs "
          "and timed streams over their supplied totals.\n")
    by_device: dict[Device, list[Capture]] = defaultdict(list)
    for capture in captures:
        by_device[capture.run.device].append(capture)
    for row in ranked:
        print(f"### Q{row.query}\n")
        for device, samples in by_device.items():
            print(f"**{device.name}**\n")
            rows = list(family_rows(row.query, samples))
            if rows:
                print("| Family | Native operators | Mean cumulative time (ms) "
                      "| Runs | Streams |")
                print("| --- | --- | ---: | ---: | ---: |")
                print(*rows, sep="\n")
            else:
                print("Operator data unavailable for this query.")
            print()


def print_sources(
    index: Path, groups: dict[Device, list[Run]], captures: list[Capture],
) -> None:
    """Records the manifest and the exact files included in the report."""
    context = groups[Device.GPU][0].data
    print("## Sources\n")
    print(f"- {file_link(index, 'Results manifest')} at `{index}`")
    print(f"- Database `{context['database']}`")
    print(f"- DuckDB {context['duckdb_version']} · {context.get('cpu_model')} "
          f"· {context.get('gpu_model')} · GPU I/O `{context.get('io_backend')}`")
    for device, runs in sorted(groups.items()):
        print(f"- {device.name} ({len(runs)} ordinary results)")
        for run in runs:
            print(f"  - {file_link(run.path)}")
    if captures:
        print("\nOperator data comes from these separate profiled results.\n")
    for capture in captures:
        print(f"- {capture.run.device.name} · {file_link(capture.run.path)}")


def print_report(
    index: Path,
    groups: dict[Device, list[Run]],
    ranked: list[QueryLatency],
    captures: list[Capture],
    top: int,
    scenario: Scenario,
) -> None:
    """Prints the ranking, any profile sections, and the sources."""
    print("# CPU and GPU query comparison\n")
    print(f"TPC-H · seed {scenario.seed} · N={scenario.connections} "
          f"· {scenario.warmup_streams} warmup streams\n")
    print_ranking(ranked)
    if captures:
        if top:
            print_review(ranked[:top], captures)
        print_operators(ranked, captures)
    print_sources(index, groups, captures)
