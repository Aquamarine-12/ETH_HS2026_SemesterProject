# Sirius io_uring versus KvikIO

This experiment compares Sirius's native io_uring input path with the KvikIO
workaround on `sgs-gpu01`, where both completed the SF10 workload. It was run
on 2026-12-06 to assess the cost of using KvikIO consistently across nodes
whose io_uring policies differ.

## Recorded setup

| Setting | Value |
| --- | --- |
| Node | `sgs-gpu01.ethz.ch` |
| GPUs visible in `nvidia-smi` | Four NVIDIA GeForce RTX 3090 GPUs, 24 GiB each |
| GPUs configured for each run | One |
| NVIDIA driver | `595.99.02` |
| CUDA version reported by the driver | `13.2` |
| Python environment | `tpch-bench-gpu03` |
| DuckDB | `2.0.0` |
| Sirius extension version | `73ed20b1c8` |
| Extension path | `/home/ahurjui/.local/lib/sirius/sirius.duckdb_extension` |
| Database | `data/sf10.duckdb`, TPC-H SF10 |
| Database filesystem | NFS4, `home.inf.ethz.ch:/export/home/ahurjui` |
| `kernel.io_uring_disabled` | `0` during the experiment |
| Measured streams | N=1 |
| Query order | ASC, Q1 through Q22 |
| Warmup | Disabled |
| Profiling | Disabled, including Quent |
| CPU query fallback | Disabled |

The driver-reported CUDA version does not identify the toolkit used to build
the extension. The selected individual GPU, CPU allocation, and exact Python
version were not included in the supplied output.

Both arms use the same installed extension and DuckDB environment.
`--io-backend io_uring` writes `scan_manager.backend: sirius` in the startup
YAML. `--io-backend kvikio` writes `backend: kvikio` and sets
`KVIKIO_COMPAT_MODE=ON` and `KVIKIO_AUTO_DIRECT_IO_READ=0` before loading
Sirius. The KvikIO arm uses buffered POSIX reads, not GPUDirect Storage.
Both arms explicitly configure `topology.num_gpus: 1`.

## Procedure and timing

Six pairs ran sequentially, with a fresh Python process for every arm.
Odd-numbered pairs ran io_uring first; even-numbered pairs ran KvikIO first.
There were twelve complete 22-query workloads, with no external baseline.

Before opening DuckDB, each process requests database-file cache eviction
with `fsync` followed by `POSIX_FADV_DONTNEED`. This is advisory: it does not
prove physical-disk cold reads, clear NFS server caches, or prevent another
reader from repopulating the shared page cache. Cache state evolves during
Q1 through Q22; eviction is not repeated between queries.

Each query timer includes `execute(sql).fetchall()`. Workload elapsed time
runs from the measurement barrier release to the last stream's completion.
Startup, cache reset, engine setup, cleanup, and file export are outside that
workload timer. No preliminary isolated-query pass precedes measurement.

For each pair `i`:

```text
workload_factor[i] = kvikio[i].elapsed_s / io_uring[i].elapsed_s
query_factor[i, q] = kvikio[i].latency[q] / io_uring[i].latency[q]
```

The report shows median and observed min/max across the six paired factors.
Ratios are formed before aggregation, rather than dividing backend medians.
One means equal time; above one means KvikIO took longer. Values below one
remain visible. Min/max are observed ranges, not confidence intervals. This
metric is separate from the benchmark's concurrency slowdown.

## Supplied results and limits

[observed-summary-2026-12-06.txt](observed-summary-2026-12-06.txt) preserves the
complete rounded summary supplied in chat. The workload median was **1.874**,
with range **1.795 to 1.943**: KvikIO took about 87.4% longer at the median.
Q1 had the largest median relative penalty at 2.830, followed by Q8 at 2.427.

An earlier single pair on the same node reported 2.343 QPS for io_uring and
1.836 QPS for KvikIO, saved on the cluster under
`benchmark/results/io-compare-bxyLHj/`. It is not part of the six-pair summary.
Its smaller difference should not replace the repeated experiment's result.

The repeated raw files are `io_uring-1.json` through `io_uring-6.json` and
`kvikio-1.json` through `kvikio-6.json`, under the cluster's
`benchmark/results/io-repeats-*/` directory. The exact suffix was not supplied.
Those JSON files and generated settings/YAML have not been copied here.
The archived summary cannot reconstruct individual pairs or absolute times.

The measured gap is substantial on this RTX 3090 setup. The summary alone
does not identify its cause or which queries contribute most absolute time.
It does not establish warm-cache behavior, concurrent-stream behavior, or
the effect on other GPUs. Using KvikIO everywhere would standardize the input
backend, but these results do not establish that GPU rankings stay unchanged.
Profiling was proposed; no completed profiles were supplied for this comparison.

## Reproduction

On an allocated GPU node, activate the matching DuckDB 2.0/Sirius environment.
From `benchmark/`, run:

```bash
bash experiments/io_uring_vs_kvikio/run.sh
```

The runner uses the active `benchmark.py` and creates a new
`results/io-repeats-XXXXXX/` directory. It saves ordinary result JSON,
settings, startup YAML, an environment record, and `summary.txt`. A failed
benchmark stops the experiment. This folder preserves the procedure and
observations, without freezing the benchmark code or extension binary.

For the warm-cache comparison, use the same runner with five warmup streams:

```bash
WARMUP_STREAMS=5 bash experiments/io_uring_vs_kvikio/run.sh
```

Each arm starts a fresh process and runs five concurrent, shuffled streams
of all 22 queries before the timed N=1 ASC stream. Both arms within a pair
use the same warmup orders, seeded by the sample number. Warmup time is
excluded from the paired workload and per-query factors. `WARMUP_STREAMS`
defaults to zero for the cold-cache comparison.

Path overrides are optional:

```bash
DB_PATH=data/sf10.duckdb \
SIRIUS_EXTENSION="$HOME/.local/lib/sirius/sirius.duckdb_extension" \
bash experiments/io_uring_vs_kvikio/run.sh
```

`PYTHON` selects the interpreter; `OUTPUT_ROOT` selects the output parent
(default `results`). Relative paths are resolved from `benchmark/`, even when
invoked elsewhere. Scheduler GPU visibility is preserved.

To summarize the original files without rerunning:

```bash
python experiments/io_uring_vs_kvikio/summarize.py results/io-repeats-XXXXXX
```

The summarizer uses only the Python standard library and expects exactly the
six pairs named above.
