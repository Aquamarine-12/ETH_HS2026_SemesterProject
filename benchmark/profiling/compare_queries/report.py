"""Writes the Markdown ranking, operator summaries, and review links."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from device import Device

from .latencies import QueryLatency, Run, Scenario
from .profiles import Capture
from .shares import FAMILY_NAMES, FamilyShare, QueryShares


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


def share_cells(share: FamilyShare) -> tuple[str, str]:
    """Formats one device's operator names and percentage."""
    names = ", ".join(f"`{name}`" for name in share.operators) or "—"
    percent = f"{share.percent:.2f}" if share.percent is not None else "—"
    return names, percent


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


def operator_lines(ranked: list[QueryLatency], shares: QueryShares) -> Iterator[str]:
    """Formats one side-by-side operator table per query."""
    yield "## Operator family summaries\n"
    yield (
        "Shares use recorded operator time for one query execution. The CPU "
        "denominator sums worker durations. The GPU denominator sums task "
        "Computing durations. Both include Unclassified.\n"
    )
    yield (
        "Average percentages across fully timed streams within each run, "
        "then across run means. Families absent from a fully timed execution "
        "contribute zero. A dash marks unavailable data.\n"
    )
    for row in ranked:
        cpu = shares.get(Device.CPU, {}).get(row.query, {})
        gpu = shares.get(Device.GPU, {}).get(row.query, {})
        if not (cpu or gpu):
            continue
        yield f"### Q{row.query}\n"
        yield "| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |"
        yield "| --- | --- | --- | ---: | ---: |"
        for family in FAMILY_NAMES:
            cpu_share = cpu.get(family, FamilyShare())
            gpu_share = gpu.get(family, FamilyShare())
            if family == "Unclassified" or cpu_share.operators or gpu_share.operators:
                cpu_names, cpu_percent = share_cells(cpu_share)
                gpu_names, gpu_percent = share_cells(gpu_share)
                yield (
                    f"| {family} | {cpu_names} | {gpu_names} "
                    f"| {cpu_percent} | {gpu_percent} |"
                )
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
    shares: QueryShares,
) -> str:
    """Renders the tables first, followed by context and source links."""
    lines = ["# CPU and GPU query comparison\n"]
    lines.extend(ranking_lines(ranked))
    if captures:
        lines.extend(operator_lines(ranked, shares))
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
