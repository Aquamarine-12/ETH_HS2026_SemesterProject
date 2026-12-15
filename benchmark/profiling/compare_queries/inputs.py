"""Resolves report inputs from the saved sweep or profiling experiment."""

from pathlib import Path

from json_io import JsonObject, read_json

from .latencies import Scenario


def resolve_manifest(source: Path) -> Path:
    """Accepts a manifest file or its enclosing results directory."""
    source = source.resolve()
    if not source.is_dir():
        return source
    for name in ("index.json", "pairs.json"):
        manifest = source / name
        if manifest.is_file():
            return manifest
    raise FileNotFoundError(f"Expected index.json or pairs.json in {source}")


def selected_entries(
    manifest: Path, scenario: Scenario,
) -> tuple[list[JsonObject], list[Path]]:
    """Returns sweep entries and any profiles found in a paired experiment."""
    document = read_json(manifest)
    if "runs" in document:
        return document["runs"], []

    entries = []
    profiles = []
    connections = str(scenario.connections)
    for pair in document["pairs"]:
        if (pair["seed"], pair["warmup_streams"]) != (
            scenario.seed, scenario.warmup_streams,
        ):
            continue
        for arm in pair["executions"]:
            result = arm["results"].get(connections)
            if result is None:
                continue
            if arm["profile"]:
                profiles.append(manifest.parent / result)
            else:
                entries.append({
                    "device": pair["device"],
                    "connections": scenario.connections,
                    "seed": pair["seed"],
                    "warmup_streams": pair["warmup_streams"],
                    "role": "baseline" if scenario.connections == 1 else "measurement",
                    "result_json": result,
                })
    return entries, profiles
