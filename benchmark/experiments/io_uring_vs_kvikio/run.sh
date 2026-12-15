#!/usr/bin/env bash
# Run six paired N=1 measurements, optionally warming each arm first.
set -euo pipefail

EXPERIMENT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BENCHMARK_DIR="$(cd -- "$EXPERIMENT_DIR/../.." && pwd)"
PYTHON="${PYTHON:-python}"
DB_PATH="${DB_PATH:-data/sf10.duckdb}"
SIRIUS_EXTENSION="${SIRIUS_EXTENSION:-$HOME/.local/lib/sirius/sirius.duckdb_extension}"
OUTPUT_ROOT="${OUTPUT_ROOT:-results}"
WARMUP_STREAMS="${WARMUP_STREAMS:-0}"

cd "$BENCHMARK_DIR"
mkdir -p "$OUTPUT_ROOT"
RESULT_DIR="$(mktemp -d "$OUTPUT_ROOT/io-repeats-XXXXXX")"
echo "Results: $RESULT_DIR (warmup streams: $WARMUP_STREAMS)"

# Record the same node/storage checks used before the original comparison.
{
  date --iso-8601=seconds
  hostname
  printf 'WARMUP_STREAMS=%s\nCUDA_VISIBLE_DEVICES=%s\n' \
    "$WARMUP_STREAMS" "${CUDA_VISIBLE_DEVICES-unset}"
  cat /proc/sys/kernel/io_uring_disabled
  "$PYTHON" -c 'import duckdb; import sys; print(sys.version); print(duckdb.__version__)'
  nvidia-smi
  findmnt -T "$DB_PATH" -o TARGET,SOURCE,FSTYPE
} > "$RESULT_DIR/environment.txt"

for sample in 1 2 3 4 5 6; do
  if (( sample % 2 )); then
    backends=(io_uring kvikio)
  else
    backends=(kvikio io_uring)
  fi

  echo "Pair $sample: ${backends[*]}"
  for backend in "${backends[@]}"; do
    "$PYTHON" "$BENCHMARK_DIR/benchmark.py" benchmark \
      --db "$DB_PATH" \
      --device gpu \
      --sirius-extension "$SIRIUS_EXTENSION" \
      --io-backend "$backend" \
      --connections 1 --seed ASC --no-profile \
      --warmup --warmup-streams "$WARMUP_STREAMS" \
      --sample "$sample" \
      --output "$RESULT_DIR/$backend-$sample.json"
  done
done

"$PYTHON" "$EXPERIMENT_DIR/summarize.py" "$RESULT_DIR" \
  | tee "$RESULT_DIR/summary.txt"
