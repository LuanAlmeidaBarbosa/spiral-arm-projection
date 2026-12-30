"""Summarize absolute deviations from the reference ring at each radius."""

import csv
import sys
from decimal import Decimal
from pathlib import Path
from statistics import median


def summarize(path: Path) -> dict[str, Decimal]:
    """Return the median absolute A2 deviation for each path, excluding zero tilt."""
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    baseline = {
        r["radius_px"]: Decimal(r["A2"])
        for r in rows
        if r["tilt_deg"] == "0" and r["path"] == "circle"
    }
    return {
        name: median(
            abs(Decimal(r["A2"]) - baseline[r["radius_px"]])
            for r in rows
            if r["tilt_deg"] != "0" and r["path"] == name
        )
        for name in ("circle", "ellipse")
    }


if __name__ == "__main__":
    print(summarize(Path(sys.argv[1])))
