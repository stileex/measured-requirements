#!/bin/bash
# Refreshes data/ from the platform: the current measurements, as published at stileex.xyz.
set -euo pipefail
cd "$(dirname "$0")/.."
curl -fsS https://stileex.xyz/data/measurements.json -o data/measurements.json.tmp
curl -fsS https://stileex.xyz/data/measurements.csv -o data/measurements.csv.tmp
python3 -c 'import json, sys; d = json.load(open(sys.argv[1])); assert d["license"] == "CC BY 4.0" and d["measurements"], "empty or unlicensed"' data/measurements.json.tmp
mv data/measurements.json.tmp data/measurements.json
mv data/measurements.csv.tmp data/measurements.csv
echo "$(python3 -c 'import json; print(len(json.load(open("data/measurements.json"))["measurements"]))') measurements"
