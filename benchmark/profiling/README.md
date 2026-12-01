# Operator visibility check

`capture_profile.py` captures one TPC-H query's native DuckDB 2.0 JSON and HTML
profiling output.
Run the same query once on CPU and once on Sirius GPU to establish what the
installed engines expose through the common DuckDB Python profiling API.
The default is Q9, which exercises scans, joins, and aggregation on CPU.

From `benchmark/`, using the same DuckDB 2.0 environment for both:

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
  `get_profiling_information(format="json")`, with no schema normalization.
- `profile.html`: DuckDB's native visualization returned by
  `get_profiling_information(format="html")`. Open it in a browser, or copy it
  from the cluster and open it locally. No separate viewer installation is
  needed. Both formats come from the same completed query; HTML rendering and
  artifact writing happen outside the query timer. The query is not rerun.
- `metadata.json`: query ID, full execute-and-fetch latency, result row count,
  package/engine versions, relevant actual engine settings, hardware, and GPU
  I/O backend/visibility when applicable. Fixed methodology is documented here
  rather than repeated in JSON fields.
- `query.sql`: the exact query submitted.
- `sirius.yaml`: the benchmark-generated startup configuration for GPU runs.

Inspect the operator trees and their available timing/cardinality fields in
both profiles. Collection uses `tracked_metrics = ['*']` and `no_output` on
DuckDB 2.0. HTML is rendered directly from the engine's completed profile;
no JSON conversion or `legacy_metrics_format` setting is needed.
A GPU backend label alone does not establish that DuckDB exposes every
internal GPU operator. The recorded fallback setting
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

## Cluster captures

The supplied DuckDB 2.0.0 Q9 captures at SF10 returned 175 rows on both CPU
and GPU. The CPU JSON contains 22 operator nodes, while GPU execution appears
as a result collector and one extension node. HTML presents the available
DuckDB profile; it cannot reveal unrecorded internal Sirius operators.

Those supplied captures predate HTML output. Rerun the commands above with the
updated script to obtain JSON and HTML together in a new directory. Native
HTML rendering still needs validation in the cluster environment.
