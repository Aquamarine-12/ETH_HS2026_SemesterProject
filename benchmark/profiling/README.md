# Query profiles and GPU traces

## Profile the benchmark workload

Use the normal benchmark entry point for concurrent, ordered streams:

```bash
python benchmark.py benchmark --db data/sf10.duckdb --device cpu \
  --connections 4 --seed DESC --profile
```

This executes all four Q22-to-Q1 streams and retains every query's native JSON
and HTML. The benchmark prints its result and profile directories. To inspect
Q7, open `<result-stem>.profiles/n4/stream-0/q07.html` and the equivalent files
for streams 1, 2, and 3. Each stream's `timeline.json` records execute-and-fetch
start/end offsets from the common workload release, allowing overlaps to be
reconstructed. It contains measured/configured values only.

`--profile` also works with `--config`, shared warm batches, and `sweep.py`.
`--no-profile` overrides `[run].profile = true`; the default is off. The
collector has no dependency on the benchmark execution core. Each worker owns
its capture buffer, and native JSON/HTML are retrieved before its next query.
Profile export waits until engine cleanup, including all Ns in a warm batch.
Retention, retrieval, and HTML rendering still affect workload timing.

Results record one `profiles_dir` for CPU or GPU profiling. Native captures
are separated by `n<N>/stream-<id>/`. All Ns in a warm batch share the first
result's profile directory. GPU benchmark profiling enables Quent with NVTX
disabled and writes its process-wide traces to `profiles_dir/quent/`.
Warmup code does not enable DuckDB profiling, label queries, or retrieve
profiles. Startup-enabled Quent can still record warmup events internally;
measured queries have labels such as `n4_stream0_q7`.
Ordinary GPU benchmark runs explicitly disable Quent.

Overhead measurement is a separate, explicitly invoked
[paired experiment](../experiments/profiling_overhead/README.md), with text-only
summaries and profiled/ordinary time ratios (1 means unchanged).

The [query comparison report](compare_queries/README.md) ranks ordinary
CPU and GPU latency gaps and links the operator summaries to the saved
profiles for manual review.

## Standalone visibility check

`capture_profile.py` captures one TPC-H query's native DuckDB 2.0 JSON and HTML
profiling output.
GPU captures also enable Sirius's Quent exporter automatically, saving its
native execution traces for the existing Quent UI. There is no `--quent` flag.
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
GPU captures set `sirius.telemetry.enable_quent: true`,
`enable_nvtx: false`, and an absolute `output_directory` pointing to the
capture's `quent/` directory before loading Sirius. The selected query
is labeled `tpch_q9` (or the requested query number) before profiling and timing.
The cache reset flushes the database file and requests eviction with
`POSIX_FADV_DONTNEED`; this is advisory and eviction remains unverified.

Each capture contains these artifacts. DuckDB profiles and metadata are written
after the query finishes; Sirius writes Quent traces during execution.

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
- `quent/`: native Sirius execution traces, including any exporter-created
  session subdirectories, for GPU runs. These are not converted or summarized.

Inspect the operator trees and their available timing/cardinality fields in
both profiles. Collection uses `tracked_metrics = ['*']` and `no_output` on
DuckDB 2.0. HTML is rendered directly from the engine's completed profile;
no JSON conversion or `legacy_metrics_format` setting is needed.
A GPU backend label alone does not establish that DuckDB exposes every
internal GPU operator. The recorded fallback setting
and operator tree are evidence to inspect, not a substitute for a GPU trace.
Do not interpret an absent operator or metric as a zero-duration operation.

Profiling overhead measurement belongs in a separate
`experiments/profiling_overhead/` experiment and is not run here.

Profiling changes execution timing. Operator times may accumulate overlapping
work across threads and must not be summed into query wall-clock latency.
The script's elapsed time includes profiling and, on GPU, Quent collection.
It is diagnostic, not an unprofiled performance result. NVTX collection and
detailed kernel analysis remain deferred.

## Open GPU traces in Quent

Use a Sirius source checkout with its Pixi environment and the integrated
Quent viewer. The viewer is separate from the installed `.duckdb_extension`;
the profiling script does not install or start it. Use a viewer compatible
with the extension that produced the traces: Sirius documents the trace
schema as experimental.

From that Sirius checkout, pass the capture's entire `quent/` directory:

```bash
pixi run quent /absolute/path/to/results/visibility-q9-gpu/quent
```

Open <http://localhost:8080>, select the captured Sirius engine and `tpch_q9`,
then inspect the query plan, execution timeline, and Operators tab. Start with
the expensive operators, their task durations, and gaps or overlaps across
executor resources. These instrumented task/operator intervals do not by
themselves provide per-kernel occupancy, bandwidth, or stall metrics.

You can copy the complete `quent/` directory from the cluster and run the
compatible viewer locally. Alternatively, run the viewer on the cluster and
forward port 8080 over SSH to access it from your local browser.

The first cluster check is that the UI opens the labeled Q9 plan and its
execution timeline.

References: [DuckDB profiling](https://duckdb.org/docs/2.0/dev/profiling),
[DuckDB metrics](https://duckdb.org/docs/2.0/dev/metrics),
[Sirius Quent setup and viewer](https://github.com/sirius-db/sirius/blob/main/docs/super-sirius/quent-telemetry.md).

## Cluster captures

The supplied DuckDB 2.0.0 Q9 captures at SF10 returned 175 rows on both CPU
and GPU. The CPU JSON contains 22 operator nodes, while GPU execution appears
as a result collector and one extension node. HTML presents the available
DuckDB profile; it cannot reveal unrecorded internal Sirius operators.

The user has confirmed both native HTML output and the standalone Quent viewer
workflow on the cluster. The new benchmark-integrated multistream collection
still needs a cluster run using the updated code.
