#!/bin/bash
# Refreshes data/ from the platform: the current measurements, as published at stileex.xyz.
# Nothing in data/ changes unless both files were fetched and passed scripts/check.py.
set -euo pipefail
cd "$(dirname "$0")/.."

new=$(mktemp -d)
trap 'rm -rf "$new"' EXIT

for file in measurements.json measurements.csv; do
  curl -fsS --proto '=https' --connect-timeout 10 --max-time 120 --retry 5 --retry-all-errors \
    "https://stileex.xyz/data/$file" -o "$new/$file"
done

python3 scripts/check.py data "$new/measurements.json" "$new/measurements.csv" data/measurements.json
cp "$new/measurements.json" "$new/measurements.csv" data/
