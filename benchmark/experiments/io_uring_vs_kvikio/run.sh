#!/usr/bin/env bash
# Repeat the six N=1 backend pairs reported on sgs-gpu01 on 2026-12-06.
set -euo pipefail

EXPERIMENT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BENCHMARK_DIR="$(cd -- "$EXPERIMENT_DIR/../.." && pwd)"
PYTHON="${PYTHON:-python}"
DB_PATH="${DB_PATH:-data/sf10.duckdb}"
SIRIUS_EXTENSION="${SIRIUS_EXTENSION:-$HOME/.local/lib/sirius/sirius.duckdb_extension}"
OUTPUT_ROOT="${OUTPUT_ROOT:-results}"

cd "$BENCHMARK_DIR"
mkdir -p "$OUTPUT_ROOT"
RESULT_DIR="$(mktemp -d "$OUTPUT_ROOT/io-repeats-XXXXXX")"
echo "Results: $RESULT_DIR"

# Record the same node/storage checks used before the original comparison.
{
  date --iso-8601=seconds
  hostname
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
      --connections 1 --seed ASC --no-warmup --no-profile \
      --sample "$sample" \
      --output "$RESULT_DIR/$backend-$sample.json"
  done
done

"$PYTHON" "$EXPERIMENT_DIR/summarize.py" "$RESULT_DIR" \
  | tee "$RESULT_DIR/summary.txt"
