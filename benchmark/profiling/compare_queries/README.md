# Compare CPU and GPU queries

Run the offline report from the project root:

```bash
python3 benchmark/profiling/compare_queries/compare.py \
  selected_results/sweep-20261122-205726-372682/index.json \
  --seed ASC --warmup-streams 0 \
  --profiles \
    benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-*/on/baseline.json \
    benchmark/results/io-profiles-l6JWi6/io_uring.json \
  > benchmark/results/query-comparison-sf10-asc-n1-cold.md
```

Each report requires one `--seed` and one exact `--warmup-streams` count.
`--seed` accepts `ASC`, `DESC`, `ASC-DESC`, or an integer shuffle seed.
Use `--warmup-streams 0` for cold cache and the recorded positive count for
a specific warm-cache run.

Omit `--profiles` for the latency ranking alone. When providing profiles,
pass the top-level benchmark result JSON for each capture in the selected
scenario. The command rejects profiled results from a different seed or
warmup count. Captures are optional for each device. The script resolves
their `profiles_dir` and uses the GPU labels saved in
`n1/stream-0/timeline.json`. `--top` sets the number of queries in the manual
review shortlist and defaults to three. The script uses Python 3.11+ and
runs without launching DuckDB or Quent.

## Latency ranking

The report selects ordinary N=1 baselines from the sweep index, including
references marked `included: false`. Older results with no `profile` field
are treated as ordinary. Index entries select the scenario. Each selected
result file must match the requested order and warmup setting, and the
measured sequence must agree across the selected runs. At least one
ordinary result is required from each device.

For each query, average its execute-and-fetch latency across the selected
results for each device. Subtract the CPU mean from the GPU mean and sort
by the signed gap. Positive gaps mean GPU took longer. Each result
contributes one observation. The existing plots use medians.

The report lists the index, source runs, and sample counts. It checks the
recorded database, DuckDB version, CPU model, and GPU settings across the
applicable runs. Use a sweep with a single GPU I/O backend and compatible
profiled captures.

## Operator summaries

The nine families are base-table scans, joins, aggregation, sorting and
top-N, filtering, projection and expressions, intermediate results,
partitioning and batch combining, and result collection. The tables retain
native names, including unfamiliar names under **Unclassified**.

- **DuckDB CPU.** For one query capture, add the native `timing` values of
  physical operators in a family. This is cumulative worker time.
- **Sirius GPU.** Use the saved per-entity Quent NDJSON. An operator interval
  starts at its task's `Computing` event and ends at that task's next event
  by sequence number. Merge overlapping intervals across all tasks and
  operators in the family. The result is elapsed time with the family
  active in Sirius's instrumentation. Different families can overlap.

Average each engine's family totals over the captures with a recorded
value. The report shows timed captures over supplied captures. A family
with operator names and no usable timing has a dash for its mean. Treat
CPU and GPU timing columns as separate diagnostic measures. The ordinary
ranking and the operator summaries use different source runs.

## Manual review

Open the CPU HTML from the shortlist and open the corresponding capture in
Quent using the [viewer instructions](../README.md#open-gpu-traces-in-quent).
Select the exact query label printed in the report. For each reviewed query,
record the following in a separate notes file:

- Query, cache condition, and capture files used
- Candidate stage and original operator names on both engines
- Tables, filters, join keys, and row counts available for the comparison
- Timeline evidence and any ambiguity about which stage delays completion
- Finding and the next measurement, if needed

Keep the notes beside the generated report so the report can be regenerated
from the raw artifacts while the review stays intact.

## Code layout

- `compare.py` handles command-line arguments and loads report inputs.
- `latencies.py` selects archived runs and calculates the latency ranking.
- `profiles.py` loads captures and aggregates timings into operator families.
- `quent_trace.py` reads Sirius events and merges overlapping intervals.
- `report.py` renders the Markdown tables and manual review links.
