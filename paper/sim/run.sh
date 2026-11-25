#!/usr/bin/env bash
# Reproduces sim.csv (about 30 min on 8 cores). The seeds and the thread count are fixed,
# so the output is reproducible bit for bit.
set -euo pipefail
export SANTA_THREADS=8
cd "$(dirname "$0")"
cargo build --release -q
SMALL=$(python3 -c "
import math
ns = set(range(2, 21)) | {round(10**(k/8)) for k in range(10, 33)}
print(' '.join(map(str, sorted(n for n in ns if n <= 10000))))")
LARGE="15849 25119 39811 63096 100000"
{ ./target/release/santa-sim 10000000 20261124 $SMALL
  ./target/release/santa-sim 4000000 20261125 $LARGE | tail -n +2; } > sim.csv
