#!/usr/bin/env python3
"""Checks the data before it is published, and the README against the data.

  check.py data <new.json> <new.csv> [<current.json>]   the files just fetched are whole
  check.py readme <README.md> <measurements.csv>        the README names every column

An application of the current file that is missing from the new one stops the refresh. When it was
retired on purpose, run the workflow by hand with "allow_removals".
"""
import csv
import json
import os
import re
import sys

PROFILES = {"idle", "light", "sustained"}
FIGURES = (
    "working_memory_median_bytes",
    "working_memory_peak_bytes",
    "cpu_p95_vcpu",
    "memory_to_plan_bytes",
    "validated_vcpu",
    "validated_memory_mib",
    "simulated_users",
    "dataset_size",
)


def stop(message):
    sys.exit(f"::error::{message}")


def applications(path):
    """The applications of a file, each with the version, the date and the method of its measurement."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("license") != "CC BY 4.0":
        stop(f"{path}: the license is not CC BY 4.0")
    measurements = data.get("measurements") or []
    found = {m["id"]: (m["version"], m["date"], m["methode"]) for m in measurements}
    if not found:
        stop(f"{path}: no measurement")
    if len(found) != len(measurements):
        stop(f"{path}: an application appears twice")
    return found


def check_data(new_json, new_csv, current_json=None):
    new = applications(new_json)

    with open(new_csv, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        missing = {"application", "version", "date", "method", "profile", *FIGURES} - set(reader.fieldnames or [])
        if missing:
            stop(f"{new_csv}: missing columns {sorted(missing)}")
        profiles = {}
        for row in reader:
            application = row["application"]
            profiles.setdefault(application, []).append(row["profile"])
            # The two files are fetched one after the other: they must hold the same measurement.
            measurement = (row["version"], row["date"], row["method"])
            if measurement != new.get(application, measurement):
                stop(f"{application}: {' '.join(measurement)} in the CSV, {' '.join(new[application])} in the JSON")
            for name in FIGURES:
                # A profile that could not be measured has empty figures, which is allowed.
                if row[name]:
                    try:
                        float(row[name])
                    except ValueError:
                        stop(f"{new_csv}: {application}, {row['profile']}: {name} is not a number")

    if set(profiles) != set(new):
        stop(f"the JSON and the CSV do not hold the same applications: {sorted(set(profiles) ^ set(new))}")
    for application, found in profiles.items():
        if sorted(found) != sorted(PROFILES):
            stop(f"{new_csv}: {application} has the profiles {found}")

    if current_json and os.path.exists(current_json):
        gone = set(applications(current_json)) - set(new)
        if gone and os.environ.get("ALLOW_REMOVALS") != "true":
            stop(f"applications missing from the new data: {sorted(gone)}")
    print(f"{len(new)} measurements")


def check_readme(readme, csv_path):
    with open(csv_path, encoding="utf-8", newline="") as f:
        columns = next(csv.reader(f))
    with open(readme, encoding="utf-8") as f:
        documented = re.findall(r"^\| `([a-z0-9_]+)` \|", f.read(), re.M)
    if columns != documented:
        stop(f"README.md and measurements.csv name different columns: {sorted(set(columns) ^ set(documented)) or 'another order'}")
    print(f"{len(columns)} columns documented")


if __name__ == "__main__":
    commands = {"data": check_data, "readme": check_readme}
    if len(sys.argv) < 4 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]](*sys.argv[2:])
