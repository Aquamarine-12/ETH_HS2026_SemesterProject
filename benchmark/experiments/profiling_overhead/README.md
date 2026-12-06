# Profiling overhead experiment

This explicitly invoked experiment runs the same benchmark with profiling off
and on. It reuses the ordinary settings, workload, and subprocess command.
Reusable profile collection stays in `benchmark/profiling/`; ordinary
profiling does not launch this experiment.

From `benchmark/`, using the cluster DuckDB 2.0 environment:

```bash
python experiments/profiling_overhead/run.py \
  --config configs/sf10-benchmarks.toml --db data/sf10.duckdb \
  --devices cpu --seed DESC --output results
```

The example uses the configured repetitions, connection sequence, and warmup
counts, selecting CPU and DESC. `--devices`, `--seed`/`--seeds`,
`--connections`, `--warmup-streams`, `--samples`, and `--io-backend` override
the corresponding TOML selections. `--db` and `--output` are explicit
working-directory-relative paths; TOML paths remain relative to the TOML file.
The driver always runs both profiling states, overriding `[run].profile`.

For a smaller functional trial:

```bash
python experiments/profiling_overhead/run.py \
  --config configs/sf10-benchmarks.toml --db data/sf10.duckdb \
  --devices cpu --seed DESC --connections 2 4 --samples 2 --output results
```

Filtering connection counts changes the warm history: this trial measures
N=1, N=2, then N=4. Keep the original connection sequence when comparing its
original warm-sweep trajectory. N=1 is always included as each arm's reference.

## Pairing and timing

- Cold comparisons pair two fresh processes at each N. Each uses the ordinary
  advisory database-file cache reset. This does not guarantee physical-disk
  cold reads or identical storage-cache contents.
- Warm comparisons pair two complete fresh batches. Both run the same warmup
  orders once, then N=1 and the selected larger Ns ascending. Streams and
  warmup seeds match within pairs; neither arm inherits the other's engine.
- Each arm uses its own N=1 baseline. Overhead ratios compare the two arms at
  the same N, independently of the usual concurrency slowdown metric.
- Which arm runs first is balanced across repetitions, then shuffled with
  `--order-seed` (default 0). Actual execution order and commands are retained.
- GPU profiling enables DuckDB profiling and Quent together. The off arm
  explicitly disables Quent. NVTX is disabled in both arms. This measures the
  combined feature, not separate contributions from each profiler.

For each repeat:

```text
workload_ratio = profiled.elapsed_s / ordinary.elapsed_s
command_ratio = profiled_process_seconds / ordinary_process_seconds
query_ratio[q] = mean(profiled_latency[:, q]) / mean(ordinary_latency[:, q])
```

There is no subtraction or percentage conversion. `1.0000x` means unchanged,
`1.1000x` means 10% longer, and `0.9000x` means 10% shorter. Values below 1
are retained; they may reflect measurement variation or changed contention.

For each query, average across streams separately in each arm, then divide
the profiled mean by the ordinary mean. A stream can encounter different
query overlap in the two runs, so grouping by arm before dividing avoids
making the ratio depend on which stream ID experienced a slow execution.
The report shows the median and observed min/max of the resulting ratios
across independent pairs. The min and max describe the observed runs.

Query latency is execute-and-fetch time. Workload time additionally includes
query labeling and profile retrieval/HTML rendering between queries, including
the last query's capture. Native profile strings are retained in memory; files
are exported only after engine cleanup, or after the entire warm batch.
Buffering and instrumentation can change cache state and scheduling.

Full-command timing includes process setup, warmup, every measurement, engine
cleanup, and artifact export. For warm runs it describes the complete batch;
it is not attributed to each individual N.

## Output

Each invocation creates `profiling-overhead-<timestamp>/` under the selected
output root. It prints the final text report and saves the same `summary.txt`.
No plots, CSV tables, or JSON summary statistics are generated.

Raw benchmark JSON/settings, per-process `.log` files, native profiles, and GPU
YAML/traces are retained under
`<device>/warmup-<count>/seed-<order>/sample-XX/{off,on}/`.
`settings.json` records experiment inputs. `pairs.json` records actual pair
order, commands, process durations, logs, and relative result paths; it is
updated after each completed pair. These JSON files are raw provenance.

Child console output goes to its `.log`; a failed child reports that path and
stops the experiment. Completed raw results and pairs remain available.
