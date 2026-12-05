"""Reconcile saved evidence without displaying earnings."""
import csv
import json
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parents[1]
guided = root / "results/guided"
with (guided / "campus-field.tsv").open(encoding="utf-8", newline="") as stream:
    grid = {(r["UNITID"], r["CIPCODE"]): r for r in csv.DictReader(stream, delimiter="\t")}
with (root / "verification/manual.tsv").open(encoding="utf-8-sig", newline="") as stream:
    manual = list(csv.reader(stream, delimiter="\t"))
assert len(grid) == 28 and len(manual) == 9
seen = set()
amounts = [[] for _ in range(4)]
for row in manual[1:]:
    assert len(row) == 10
    for j in range(4):
        uid = row[4 + j % 2]
        if not uid:
            assert not row[j] and not row[6 + j]
            continue
        key = uid, ("4506", "4201")[j // 2]
        seen.add(key)
        assert grid[key]["EARN_MDN_5YR"] == row[j]
        assert grid[key]["csv_row"] == row[6 + j]
        if row[j]:
            amounts[j].append(int(row[j]))
assert seen == grid.keys()
headline = None
if min(map(len, amounts)) >= 3:
    a, b, c, d = map(median, amounts)
    headline = (a - b) - (c - d)
assert headline == json.loads((guided / "analysis.json").read_text())["all_reporting"]["headline"]
print("Verified 28 source references and availability/value pairs; headline reconciled.")
