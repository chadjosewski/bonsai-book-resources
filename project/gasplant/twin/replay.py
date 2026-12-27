"""Simulated plant only. From a COPY of twin/, run python replay.py frames.
Creates a portable directory. No network, live data, plant writes or overwritten output.
"""
import csv
from datetime import datetime, timedelta
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

TAG = "LT-1005"
CLOCK = "2027-06-01T"
TIMES = ("1200", "1345", "1400", "1415", "1430", "1445", "1500", "1515", "1530", "1545", "1600", "1615")
INTERVAL = timedelta(minutes=15)


def moment(hhmm):
    return CLOCK + hhmm[:2] + ":" + hhmm[2:] + ":00"


def reading(rows, when, config):
    """One point at one requested time. Never substitute a value from the future."""
    last = None
    value = None
    matches = {}
    for row in rows:
        stamp = datetime.fromisoformat(row["time"])
        if stamp <= when:
            matches.setdefault(stamp, []).append(row[TAG])
    for stamp, raw in sorted(matches.items()):
        if len(raw) != 1:
            if stamp == when:
                return "conflict", last, None
            continue
        try:
            number = float(raw[0])
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            last, value = stamp, number
    if last != when:
        return ("stale" if last and when - last > INTERVAL else "unknown"), last, None
    a, b = config["alarm"]
    lo, hi = config["band"]
    state = "alarm" if not a <= value <= b else "normal" if lo <= value <= hi else "warning"
    return state, last, value


def exercise(rows, config):
    start = datetime.fromisoformat(CLOCK + "00:00:00")
    if [r["time"] for r in rows] != [(start + i * INTERVAL).isoformat() for i in range(96)]:
        raise ValueError("Expected a complete day of ordered quarter hours")
    if any(reading(rows, datetime.fromisoformat(r["time"]), config)[2] is None for r in rows):
        raise ValueError("Missing or invalid control value")
    at = datetime.fromisoformat(moment("1445"))
    changed = [dict(r) for r in rows]
    sample = next(r for r in changed if r["time"] == at.isoformat())
    sample[TAG] = ""
    missing = reading(changed, at, config)
    conflict = reading(rows + [dict(sample, **{TAG: "40"})], at, config)
    delayed = reading(changed, at + timedelta(minutes=1), config)
    restored = reading(rows, at, config)
    if [s[0] for s in (missing, conflict, delayed, restored)] != ["unknown", "conflict", "stale", "warning"]:
        raise ValueError("Unexpected fault response")
    for key, result in zip(("empty", "duplicate", "pause", "restore"), (missing, conflict, delayed, restored)):
        print(key, result[0], "last valid", result[1].isoformat(), result[2])
    return [reading(rows, datetime.fromisoformat(moment(h)), config) for h in TIMES]


def main(out):
    from pxr import Usd, UsdShade
    with open("readings.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    config = json.loads(Path("sensors.json").read_text(encoding="utf-8"))[TAG]
    if config["unit"] != "%":
        raise ValueError("Unexpected unit")
    states = exercise(rows, config)
    if out.exists():
        raise FileExistsError("Choose a new folder")
    out.mkdir()
    shutil.copy2("usd/MBR-C01.usdc", out)
    shutil.copytree("usd/textures", out / "textures")
    for file in ("twin_state.py", "readings.csv", "sensors.json"):
        shutil.copy2(file, out)
    for h in TIMES:
        subprocess.run([sys.executable, "twin_state.py", "MBR-C01.usdc", "readings.csv", "sensors.json",
                        moment(h), f"MBR-twin-{h}.usda"], cwd=out, check=True, stdout=subprocess.DEVNULL)
    ranks = ["normal", "unknown", "warning", "alarm"]
    for h, (expected, _, value) in reversed(list(zip(TIMES, states))):
        stage = Usd.Stage.Open(str(out / f"MBR-twin-{h}.usda"))
        targets = {p.GetAttribute("ifc:tag").Get(): p for p in stage.Traverse()
                   if p.GetAttribute("ifc:tag").Get() in (TAG, "LT-1007", "V-103")}
        point = targets[TAG]
        observed = point.GetAttribute("twin:status").Get()
        if observed != expected or point.GetAttribute("twin:value").Get() != value:
            raise ValueError(f"Stale observation at {h}")
        other = targets["LT-1007"].GetAttribute("twin:status").Get()
        for key, status in [(TAG, observed), ("V-103", max(observed, other, key=ranks.index))]:
            binding = UsdShade.MaterialBindingAPI(targets[key]).ComputeBoundMaterial()[0]
            if not binding or binding.GetPath().name != "Status_" + status:
                raise ValueError(f"{key} wrong material at {h}")
        print(h, TAG, value, observed, "LT-1007", other, "V-103", max(observed, other, key=ranks.index))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
