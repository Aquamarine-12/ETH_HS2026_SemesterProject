"""Attributes recorded operator timings to families in saved captures."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from device import Device
from json_io import JsonObject, read_json

from .latencies import (
    CONTEXT_KEYS, GPU_KEYS, QUERIES, Run, check_consistency, read_run,
)
from .quent_trace import (
    Interval, quent_pipelines, quent_queries, quent_tasks, union_ms,
)


FAMILIES = {
    "Base-table scans": ("TABLE_SCAN", "GPU_SCAN"),
    "Joins": (
        "HASH_JOIN", "NESTED_LOOP_JOIN", "LEFT_DELIM_JOIN", "RIGHT_DELIM_JOIN",
        "DENSE_COUNT_JOIN",
    ),
    "Aggregation": (
        "HASH_GROUP_BY", "PERFECT_HASH_GROUP_BY", "UNGROUPED_AGGREGATE",
        "MERGE_GROUP_BY", "MERGE_AGGREGATE",
    ),
    "Sorting and top-N": (
        "ORDER_BY", "TOP_N", "SORT_SAMPLE", "SORT_PARTITION", "MERGE_SORT",
        "MERGE_TOP_N",
    ),
    "Filtering": ("FILTER", "DYNAMIC_FILTER", "BUILD_FILTER"),
    "Projection and expressions": ("PROJECTION",),
    "Intermediate results": ("CTE", "CTE_SCAN", "COLUMN_DATA_SCAN"),
    "Partitioning and batch combining": ("PARTITION", "CONCAT"),
    "Result collection": ("RESULT_COLLECTOR",),
}
FAMILY_OF = {
    name: family for family, names in FAMILIES.items() for name in names
}


@dataclass
class FamilyTime:
    """Holds native names and one capture's time for a family."""

    names: set[str] = field(default_factory=set)
    milliseconds: float | None = None


@dataclass
class Capture:
    """Holds one profiled run and its query-level operator summaries."""

    run: Run
    directory: Path
    queries: dict[int, dict[str, FamilyTime]]
    labels: dict[int, str] = field(default_factory=dict)

    @property
    def stream(self) -> Path:
        """Locates the native captures for the measured stream."""
        return self.directory / "n1" / "stream-0"


def operators(nodes: list[JsonObject]) -> Iterator[JsonObject]:
    """Walks DuckDB's physical operator tree."""
    for node in nodes:
        yield node
        yield from operators(node.get("children", []))


def cpu_families(path: Path) -> dict[str, FamilyTime]:
    """Adds cumulative worker time within each family for one CPU capture."""
    grouped: dict[str, FamilyTime] = defaultdict(FamilyTime)
    untimed = set()
    for node in operators(read_json(path)["operator"]):
        name = node["type"]
        family = FAMILY_OF.get(name, "Unclassified")
        current = grouped[family]
        current.names.add(name)
        timing = node.get("timing")
        if timing is None:
            untimed.add(family)
        else:
            current.milliseconds = (current.milliseconds or 0) + timing * 1e3
    for family in untimed:
        grouped[family].milliseconds = None
    return grouped


def gpu_families(
    root: Path, labels: dict[int, str],
) -> dict[int, dict[str, FamilyTime]]:
    """Measures elapsed time covered by Sirius Computing intervals per family."""
    queries = quent_queries(root, labels)
    pipelines = quent_pipelines(root, queries)
    grouped: dict[int, dict[str, FamilyTime]] = defaultdict(
        lambda: defaultdict(FamilyTime)
    )
    spans: dict[tuple[int, str], list[Interval]] = defaultdict(list)
    untimed = set()
    for uid, names in pipelines.values():
        query, _, _ = queries[uid]
        for name in names.values():
            grouped[query][FAMILY_OF.get(name, "Unclassified")].names.add(name)
    for pipeline, events in quent_tasks(root, pipelines):
        uid, names = pipelines[pipeline]
        query, executing, finished = queries[uid]
        # A Computing event begins an operator interval. The next event for
        # the same task ends it, including transitions to another operator.
        for event, next_event in zip(events, [*events[1:], None]):
            _, start, kind, data = event
            if kind != "Computing":
                continue
            operator_id = data["current_operator_id"]
            if operator_id not in names:
                raise ValueError(
                    f"Q{query} references undeclared operator {operator_id} in {root}"
                )
            name = names[operator_id]
            key = query, FAMILY_OF.get(name, "Unclassified")
            if next_event is None:
                untimed.add(key)
                continue
            stop = next_event[1]
            if not executing <= start <= stop <= finished:
                raise ValueError(f"Operator interval outside Q{query} in {root}")
            spans[key].append((start, stop))
    for (query, family), intervals in spans.items():
        if (query, family) not in untimed:
            grouped[query][family].milliseconds = union_ms(intervals)
    return grouped


def load_capture(
    path: Path, groups: dict[Device, list[Run]], seed: str | int, warmup_streams: int,
) -> Capture:
    """Loads compatible profiled data independently of the latency samples."""
    run = read_run(path, seed, warmup_streams)
    if not run.data.get("profile") or not run.data.get("profiles_dir"):
        raise ValueError(f"Expected a profiled benchmark result in {path}")
    keys = CONTEXT_KEYS + (GPU_KEYS if run.device == Device.GPU else ())
    check_consistency(run, groups[run.device][0], keys)
    capture = Capture(run, (path.parent / run.data["profiles_dir"]).resolve(), {})
    if not capture.directory.is_dir():
        raise FileNotFoundError(
            f"Cannot find the profile directory {capture.directory} from {path}"
        )
    if run.device == Device.CPU:
        for query in QUERIES:
            profile = capture.stream / f"q{query:02d}.json"
            if profile.is_file():
                capture.queries[query] = cpu_families(profile)
    else:
        timeline = read_json(capture.stream / "timeline.json")
        capture.labels = {
            entry["query_id"]: entry["query_label"] for entry in timeline["queries"]
        }
        capture.queries = gpu_families(capture.directory / "quent", capture.labels)
    return capture
