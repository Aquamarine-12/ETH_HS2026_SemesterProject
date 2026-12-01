# Operator visibility check

`capture_profile.py` captures one TPC-H query's raw DuckDB profiling output.
Run the same query once on CPU and once on Sirius GPU to establish what the
installed engines expose through the common DuckDB Python profiling API.
The default is Q9, which exercises scans, joins, and aggregation on CPU.

From `benchmark/`, using the same compatible DuckDB environment for both:

```bash
python profiling/capture_profile.py --db data/sf10.duckdb --device cpu \
  --query 9 --output-dir results/visibility-q9-cpu
python profiling/capture_profile.py --db data/sf10.duckdb --device gpu \
  --query 9 --sirius-extension "$HOME/.local/lib/sirius/sirius.duckdb_extension" \
  --output-dir results/visibility-q9-gpu
```

Keep the I/O backend consistent with the working benchmark configuration.
Add `--io-backend kvikio` to the GPU command if that is the backend in use.
Scheduler GPU visibility is preserved. An explicit output directory must be
new; omit `--output-dir` for a unique timestamped directory under `results/`.
Relative database/output paths are relative to the invoking working directory.

Each invocation reuses the active `core.open_session()` setup: advisory database
file eviction before opening, one worker connection on the shared database,
and one query executed on the worker pool. It does not run preceding TPC-H
queries or warmup. Consequently, this checks visibility for a standalone query;
it does not reproduce Q9's cache history inside a full Q1–Q22 stream. Fallback,
resource defaults, GPU count, and I/O setup follow the current benchmark code.
On GPU workers, metadata queries run with GPU execution temporarily disabled;
the benchmark's GPU configuration is restored before profiling and timing.
The temporary `gpu_execution` setting is excluded from recorded engine settings.
The cache reset flushes the database file and requests eviction with
`POSIX_FADV_DONTNEED`; this is advisory and eviction remains unverified.

Artifacts are written after the query finishes:

- `profile.json`: the raw profile text returned by
  `get_profiling_information()`, with no schema normalization.
- `metadata.json`: query ID, full execute-and-fetch latency, result row count,
  package/engine versions, relevant actual engine settings, hardware, and GPU
  I/O backend/visibility when applicable. Fixed methodology is documented here
  rather than repeated in JSON fields.
- `query.sql`: the exact query submitted.
- `sirius.yaml`: the benchmark-generated startup configuration for GPU runs.

Inspect the operator trees and their available timing/cardinality fields in
both raw profiles. DuckDB 1.x and 2.x use different metric names; preserve the
raw output when comparing them. Collection uses `tracked_metrics = ['*']` on
DuckDB 2.x and `profiling_mode = 'detailed'` on 1.x, with `no_output` for both.
A GPU backend label alone does not establish
that DuckDB exposes every internal GPU operator. The recorded fallback setting
and operator tree are evidence to inspect, not a substitute for a GPU trace.
Do not interpret an absent operator or metric as a zero-duration operation.

This first check uses DuckDB profiling only. Sirius telemetry is left at the
existing benchmark defaults; it is not collected or parsed by this script.
Quent collection and operator summaries follow after the installed GPU profile
has been inspected. Profiling overhead measurement belongs in a separate
`experiments/profiling_overhead/` experiment and is not run here.

Profiling changes execution timing. Operator times may accumulate overlapping
work across threads and must not be summed into query wall-clock latency.
The script's elapsed time is diagnostic, not an unprofiled performance result.

References: [DuckDB profiling](https://duckdb.org/docs/2.0/dev/profiling),
[DuckDB metrics](https://duckdb.org/docs/2.0/dev/metrics).

## Local validation

On 2026-12-01, a generated SF0.01 database and DuckDB 1.5.6 produced a Q9
CPU profile with 173 result rows and 19 operator nodes, including scans, hash
joins, hash grouping, and sorting. Checks verified timings on every operator,
SQL/result-count identity, metadata, and refusal to overwrite an existing
capture directory. This machine has no working NVIDIA driver or local Sirius
extension. DuckDB 2.0/Sirius capture and GPU operator visibility still require
the paired commands above on the cluster.

The first supplied cluster attempt captured CPU Q9 (175 rows at SF10), but
the GPU process aborted during statement preparation. The original collector
ran system metadata queries on an already GPU-enabled worker. The collector
now routes those queries through CPU and restores GPU execution before the
TPC-H query. Stage messages distinguish metadata, profiler setup, execution,
and profile retrieval. This is a targeted fix for that dispatch mistake; the
backtrace did not identify the exact SQL statement, so the GPU retry is still
needed to establish the abort's cause and validate capture.
