"""Reads Sirius Quent query, pipeline, and task events."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
import json
from pathlib import Path
import re
from typing import TypeAlias

from json_io import JsonObject


PIPELINE_OPERATOR = re.compile(r"([A-Z][A-Z_0-9]*)\((\d+)\)")
QueryExecution: TypeAlias = tuple[int, int]  # Stream ID and TPC-H query ID.
QueryWindow: TypeAlias = tuple[QueryExecution, int, int]
TaskEvent: TypeAlias = tuple[int, int, str, JsonObject]


def quent_events(
    root: Path, entity: str,
) -> Iterator[tuple[str, int, str, JsonObject]]:
    """Reads the per-entity Quent NDJSON exported by the benchmark."""
    for path in sorted(root.glob(f"*/{entity}/*.ndjson")):
        with path.open(encoding="utf-8") as lines:
            for line in lines:
                event = json.loads(line)
                (kind, data), = event["data"].items()
                yield event["id"], event["timestamp"], kind, data


def quent_queries(
    root: Path, labels: dict[QueryExecution, str],
) -> dict[str, QueryWindow]:
    """Resolves timeline labels to completed Sirius execution intervals."""
    queries = {label: query for query, label in labels.items()}
    if len(queries) != len(labels):
        raise ValueError(f"Duplicate query labels in stream timelines for {root}")
    events: dict[str, dict[str, int]] = defaultdict(dict)
    matched = {}
    for uid, timestamp, kind, data in quent_events(root, "Query"):
        events[uid][kind] = timestamp
        if kind == "Init" and data["instance_name"] in queries:
            matched[uid] = queries[data["instance_name"]]
    if len(set(matched.values())) != len(matched):
        raise ValueError(f"Duplicate measured query labels in {root}")
    return {
        uid: (query, events[uid]["Executing"], events[uid]["Finished"])
        for uid, query in matched.items()
        if {"Executing", "Finished"} <= events[uid].keys()
    }


def quent_pipelines(
    root: Path, queries: dict[str, QueryWindow],
) -> dict[str, tuple[str, dict[int, str]]]:
    """Maps Sirius pipeline IDs to their query and physical operators."""
    plans = {
        uid: data["query_id"]["target"]
        for uid, _, kind, data in quent_events(root, "Plan")
        if kind == "Declaration" and data["query_id"]["target"] in queries
    }
    pipelines = {}
    for uid, _, kind, data in quent_events(root, "Operator"):
        if kind != "Declaration" or data["plan_id"]["target"] not in plans:
            continue
        names = {
            int(number): name
            for name, number in PIPELINE_OPERATOR.findall(data["label"])
        }
        pipelines[uid] = plans[data["plan_id"]["target"]], names
    return pipelines


def quent_tasks(
    root: Path, pipelines: dict[str, tuple[str, dict[int, str]]],
) -> Iterator[tuple[str, list[TaskEvent]]]:
    """Groups trace events by task, then orders each selected task by sequence."""
    tasks: dict[str, list[TaskEvent]] = defaultdict(list)
    created = {}
    for uid, timestamp, kind, data in quent_events(root, "Task"):
        tasks[uid].append((data["seq"], timestamp, kind, data))
        if kind == "Created" and data["pipeline_uuid"]["target"] in pipelines:
            created[uid] = data["pipeline_uuid"]["target"]
    for uid, pipeline in created.items():
        yield pipeline, sorted(tasks[uid], key=lambda event: event[0])
