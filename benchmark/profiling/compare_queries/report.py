"""Writes the Markdown ranking, operator summaries, and review links."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from statistics import mean

from device import Device

from .latencies import QueryLatency, Run
from .profiles import FAMILIES, Capture


def file_link(path: Path, label: str | None = None) -> str:
    """Formats a path independently of the generated report's location."""
    return f"[{label or path}](<{path}>)"


def print_ranking(ranked: list[QueryLatency]) -> None:
    """Prints the ordinary-run query means and signed differences."""
    print("## Query latency ranking\n")
    print("Each result contributes one latency per query. Values are arithmetic "
          "means in ms. Gaps are GPU mean minus CPU mean.\n")
    print("| Query | CPU | GPU | GPU − CPU |")
    print("| --- | ---: | ---: | ---: |")
    for row in ranked:
        print(f"| Q{row.query} | {row.cpu_ms:.2f} | {row.gpu_ms:.2f} "
              f"| {row.gap_ms:+.2f} |")
    print()


def family_rows(query: int, captures: list[Capture]) -> Iterator[str]:
    """Formats category means, raw names, and timing coverage for one query."""
    groups = [capture.queries.get(query, {}) for capture in captures]
    for family in (*FAMILIES, "Unclassified"):
        rows = [group[family] for group in groups if family in group]
        names = sorted({name for row in rows for name in row.names})
        if not names:
            continue
        times = [row.milliseconds for row in rows if row.milliseconds is not None]
        duration = f"{mean(times):.3f}" if times else "—"
        native = ", ".join(f"`{name}`" for name in names)
        yield f"| {family} | {native} | {duration} | {len(times)}/{len(captures)} |"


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
            if device == Device.CPU:
                path = capture.stream / f"q{query:02d}.html"
                details = (
                    file_link(path, "CPU HTML") if path.is_file()
                    else "CPU HTML unavailable"
                )
            else:
                path = capture.directory / "quent"
                label = capture.labels.get(query)
                details = (
                    file_link(path, "Quent trace") if path.is_dir()
                    else "Quent trace unavailable"
                )
                details += f" · label `{label}`" if label else " · label unavailable"
            if query not in capture.queries:
                details += " · measured operator data unavailable"
            result = file_link(capture.run.path, "profiled result")
            print(f"- {device.name} · {result} · {details}")
        print()


def print_operators(ranked: list[QueryLatency], captures: list[Capture]) -> None:
    """Prints within-engine averages for each query and supplied device."""
    print("## Operator family summaries\n")
    print("CPU times are cumulative worker milliseconds. GPU times are elapsed "
          "milliseconds with an operator in that family active. Overlaps count "
          "once within a GPU family. Use these two metrics for diagnosis within "
          "each engine.\n")
    print("Each timed capture contributes one value per family. The coverage "
          "column gives timed captures over supplied captures for the device.\n")
    by_device: dict[Device, list[Capture]] = defaultdict(list)
    for capture in captures:
        by_device[capture.run.device].append(capture)
    for row in ranked:
        print(f"### Q{row.query}\n")
        for device, samples in by_device.items():
            print(f"**{device.name}**\n")
            rows = list(family_rows(row.query, samples))
            if rows:
                print("| Family | Native operators | Mean (ms) | Captures |")
                print("| --- | --- | ---: | ---: |")
                print(*rows, sep="\n")
            else:
                print("Operator data unavailable for this query.")
            print()


def print_sources(
    index: Path, groups: dict[Device, list[Run]], captures: list[Capture],
) -> None:
    """Records the archive and the exact files included in the report."""
    context = groups[Device.GPU][0].data
    print("## Sources\n")
    print(f"- {file_link(index, 'Sweep index')} at `{index}`")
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
    *,
    seed: str | int,
    warmup_streams: int,
) -> None:
    """Prints the ranking, any profile sections, and the sources."""
    print("# CPU and GPU query comparison\n")
    print(f"TPC-H · seed {seed} · one connection · {warmup_streams} warmup streams\n")
    print_ranking(ranked)
    if captures:
        if top:
            print_review(ranked[:top], captures)
        print_operators(ranked, captures)
    print_sources(index, groups, captures)
