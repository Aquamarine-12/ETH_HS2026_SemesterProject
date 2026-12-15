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


def ranking_lines(ranked: list[QueryLatency]) -> Iterator[str]:
    """Formats the ordinary-run query means and signed differences."""
    yield "## Query latency ranking\n"
    yield "| Query | CPU (ms) | GPU (ms) | GPU − CPU (ms) |"
    yield "| --- | ---: | ---: | ---: |"
    for row in ranked:
        yield (
            f"| Q{row.query} | {row.cpu_ms:.2f} | {row.gpu_ms:.2f} "
            f"| {row.gap_ms:+.2f} |"
        )
    yield ""


def family_summary(
    query: int, captures: list[Capture],
) -> dict[str, tuple[str, str]]:
    """Formats the operator names and mean times for one device's captures."""
    stream_groups = [
        [capture.queries.get((stream_id, query), {})
         for stream_id in range(capture.run.connections)]
        for capture in captures
    ]
    summary = {}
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
        summary[family] = native, duration
    return summary


def review_lines(ranked: list[QueryLatency], captures: list[Capture]) -> Iterator[str]:
    """Links to the original artifacts for manual review of ranked queries."""
    yield "## Manual review shortlist\n"
    yield (
        "Use CPU HTML and Quent to match tables, predicates, join keys, and "
        "input sizes where available. Follow pipeline dependencies and overlap "
        "before attributing a delay. Record findings in a separate review file.\n"
    )
    for row in ranked:
        query = row.query
        yield f"### Q{query} ({row.gap_ms:+.2f} ms gap)\n"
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
            yield f"- {device.name} · {result}"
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
                yield f"  - Stream {stream_id} · {details}"
        yield ""


def operator_lines(ranked: list[QueryLatency], captures: list[Capture]) -> Iterator[str]:
    """Formats one side-by-side operator table per query."""
    yield "## Operator family summaries\n"
    yield (
        "CPU times are cumulative worker milliseconds. GPU times sum recorded "
        "task Computing durations in milliseconds. Overlaps count for each "
        "worker or task, so totals can exceed query wall-clock latency.\n"
    )
    yield (
        "For each query and family, average timed streams within each run, "
        "then average the run means. A dash marks unavailable data.\n"
    )
    by_device: dict[Device, list[Capture]] = defaultdict(list)
    for capture in captures:
        by_device[capture.run.device].append(capture)
    for row in ranked:
        cpu = family_summary(row.query, by_device[Device.CPU])
        gpu = family_summary(row.query, by_device[Device.GPU])
        if not (cpu or gpu):
            continue
        yield f"### Q{row.query}\n"
        yield "| Family | CPU operators | GPU operators | CPU time (ms) | GPU time (ms) |"
        yield "| --- | --- | --- | ---: | ---: |"
        for family in (*FAMILIES, "Unclassified"):
            if family in cpu or family in gpu:
                cpu_names, cpu_time = cpu.get(family, ("—", "—"))
                gpu_names, gpu_time = gpu.get(family, ("—", "—"))
                yield f"| {family} | {cpu_names} | {gpu_names} | {cpu_time} | {gpu_time} |"
        yield ""


def source_lines(
    index: Path, groups: dict[Device, list[Run]], captures: list[Capture],
) -> Iterator[str]:
    """Records the manifest and the exact files included in the report."""
    context = groups[Device.GPU][0].data
    yield "## Sources\n"
    yield f"- {file_link(index, 'Results manifest')} at `{index}`"
    yield f"- Database `{context['database']}`"
    yield (
        f"- DuckDB {context['duckdb_version']} · {context.get('cpu_model')} "
        f"· {context.get('gpu_model')} · GPU I/O `{context.get('io_backend')}`"
    )
    for device, runs in sorted(groups.items()):
        yield f"- {device.name} ({len(runs)} ordinary results)"
        for run in runs:
            yield f"  - {file_link(run.path)}"
    if captures:
        yield "\nOperator data comes from these separate profiled results.\n"
    for capture in captures:
        yield f"- {capture.run.device.name} · {file_link(capture.run.path)}"


def render_report(
    index: Path,
    groups: dict[Device, list[Run]],
    ranked: list[QueryLatency],
    captures: list[Capture],
    top: int,
    scenario: Scenario,
) -> str:
    """Renders the tables first, followed by context and source links."""
    lines = ["# CPU and GPU query comparison\n"]
    lines.extend(ranking_lines(ranked))
    if captures:
        lines.extend(operator_lines(ranked, captures))
    lines.extend((
        "## Scenario and latency method\n",
        f"TPC-H · seed {scenario.seed} · N={scenario.connections} "
        f"· {scenario.warmup_streams} warmup streams\n",
        "For each query, average latency across streams within a run and then "
        "across runs. Gaps are GPU mean minus CPU mean.\n",
    ))
    if captures and top:
        lines.extend(review_lines(ranked[:top], captures))
    lines.extend(source_lines(index, groups, captures))
    return "\n".join(lines) + "\n"
