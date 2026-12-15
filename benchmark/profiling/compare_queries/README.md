# Compare CPU and GPU queries

Run the offline report from the project root:

```bash
python3 benchmark/profiling/compare_queries/compare.py \
  selected_results/sweep-20261122-205726-372682 \
  --connections 1 --seed ASC --warmup-streams 0 \
  --profiles \
    benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-*/on/baseline.json \
    benchmark/results/io-profiles-l6JWi6/io_uring.json
```

Each report requires one `--connections`, one `--seed`, and one
`--warmup-streams` count. For example, use `--connections 4` to compare
four-connection runs. `--seed` accepts `ASC`, `DESC`, `ASC-DESC`, or an
integer shuffle seed. Use `--warmup-streams 0` for cold cache and the
recorded positive count for a specific warm-cache run.

Pass a sweep directory containing `index.json` or a profiling-overhead
experiment directory containing `pairs.json`. You can also pass either
manifest file directly. A paired experiment selects its ordinary and
profiled results for the requested scenario automatically:

```bash
python3 benchmark/profiling/compare_queries/compare.py \
  benchmark/results/profiling-overhead-20261206-195412-782050 \
  --connections 4 --seed ASC --warmup-streams 0
```

With a sweep input, omit `--profiles` for the latency ranking alone.
Supply profiled result JSON files via `--profiles` to select captures
explicitly, including when using a paired experiment. The command rejects
profiled results with a different connection
count, seed, or warmup count. Captures are optional for each device. The
script resolves their `profiles_dir` and uses the GPU labels saved in
`n<N>/stream-<id>/timeline.json`. `--top` sets the number of queries in the
manual review shortlist and defaults to three. The script uses Python 3.11+
and runs without launching DuckDB or Quent.

The command prints the path to the saved Markdown report. By default the
file goes in `benchmark/results/`, with the source directory and scenario
in its name. Use `--output PATH` to choose a different file.

## Latency ranking

The report selects ordinary results from the manifest. N=1 uses
baselines, including references marked `included: false`. Higher connection
counts use included measurements at that count. Older results with no
`profile` field are treated as ordinary. Each selected result file must
match all three scenario settings, and the measured order for each stream
ID must agree across runs. At least one ordinary result is required from
each device.

For each query, average its execute-and-fetch latency across streams
within each run, then average those run means for each device. Subtract
the CPU mean from the GPU mean and sort by the signed gap. Positive gaps
mean GPU took longer. The existing plots use medians across runs.

The report lists the manifest, source runs, and sample counts. It checks the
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
  by sequence number. Add the durations across all tasks and operators in
  the family. Overlapping tasks each contribute their full duration.

For each profiled query execution, divide each family time by the total
recorded operator time on that device. This denominator includes
**Unclassified**, which has its own row. A family absent from a fully timed
execution contributes zero. Executions with an untimed observed family or
zero recorded total are excluded from the shares.

Average the shares across timed streams within each run, then take the
arithmetic mean across runs. The report puts CPU and GPU operator names and
percentages side by side. A dash marks unavailable data. The shares describe
the mix of recorded operator work. The ordinary ranking uses separate runs
and measures end-to-end latency.

The latency ranking and operator tables appear first in the report.
Scenario details, manual review links, and sources follow.

## Plot operator shares

The comparison command also saves an `-operator-shares.json` file beside
the Markdown. It contains unrounded percentages by query and device, plus
the per-query means for each profiled run. A latency-only comparison leaves
the percentages empty. Use the same Matplotlib environment as
`benchmark/plot.py` to draw the two groups of bars.

```bash
python3 benchmark/profiling/compare_queries/plot_shares.py \
  benchmark/results/profiling-overhead-20261206-195412-782050-n4-seed-ASC-warmup-0-operator-shares.json
```

Each bar is the arithmetic mean of the query shares for that device.
Every timed query contributes equally after averaging streams within
each run and then averaging run means. The 95% percentile bootstrap
intervals resample whole runs 10,000 times with the queries kept fixed.
Each device needs at least two timed runs, and all its contributing runs
must cover the plotted queries to draw its intervals. Older JSON exports
with only query means still draw the bars.
The chart requires timed profiles from both devices.
The PNG is saved beside the JSON by default. Use `--output PATH` to choose
another destination.

To compare base-table scan shares query by query, pass the same export
to the per-query plotter:

```bash
python3 benchmark/profiling/compare_queries/plot_scan_shares.py \
  benchmark/results/profiling-overhead-20261206-195412-782050-n4-seed-ASC-warmup-0-operator-shares.json
```

Each point shows the query's mean scan share for that device, with a 95%
bootstrap interval when at least two runs have a timed share for the query.
The plotter saves a `-scans-by-query.png` file beside the input by default.

## Manual review

Open the CPU HTML from the shortlist and open the corresponding capture in
Quent using the [viewer instructions](../README.md#open-gpu-traces-in-quent).
Choose a stream and select its exact query label in Quent. For each
reviewed query, record the following in a separate notes file:

- Query, cache condition, and capture files used
- Candidate stage and original operator names on both engines
- Tables, filters, join keys, and row counts available for the comparison
- Timeline evidence and any ambiguity about which stage delays completion
- Finding and the next measurement, if needed

Keep the notes beside the generated report so the report can be regenerated
from the raw artifacts while the review stays intact.

## Code layout

- `compare.py` handles command-line arguments and loads report inputs.
- `inputs.py` resolves directories and reads the saved experiment manifests.
- `latencies.py` selects archived runs and calculates the latency ranking.
- `profiles.py` loads captures and aggregates timings into operator families.
- `quent_trace.py` reads Sirius events and orders them within each task.
- `shares.py` calculates and averages per-execution family percentages.
- `report.py` renders the Markdown tables and manual review links.
- `plot_shares.py` reads the exported percentages and draws the grouped bar chart.
- `plot_scan_shares.py` uses the benchmark's per-query plotting style for scan shares.
