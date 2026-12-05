"""Run the frozen protocol. Supply a new directory for any correction."""
import argparse
import csv
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import analyst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    out = parser.parse_args().destination
    out.mkdir(parents=True, exist_ok=False)
    tool = Path(analyst.__file__)
    comparison = json.loads(subprocess.check_output([sys.executable, tool, "compare"]))
    ids = {u for units in analyst.GROUPS.values() for u in units}
    rows, schools, _, total, header = analyst.scan(ids, analyst.FIELDS, "3")
    statuses = ("numeric", "zero", "suppressed", "missing", "absent")
    counts = {}
    grid = []
    for group, units in analyst.GROUPS.items():
        for field in analyst.FIELDS:
            bucket = dict.fromkeys(statuses, 0)
            for uid in units:
                status = analyst.state(rows, uid, field)
                bucket[status] += 1
                item = rows.get((uid, field))
                raw = item[1][analyst.METRIC] if item else ""
                grid.append([group, uid, schools[uid][0], schools[uid][1], field, 3,
                             status, raw, item[3] if item else None, item[0] if item else None])
            counts[f"{group}/{field}"] = bucket
    funnel = Counter()
    with analyst.CSV.open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream):
            if record["UNITID"] in ids:
                funnel["selected_campuses"] += 1
                if record["CREDLEV"] == "3":
                    funnel["then_bachelor"] += 1
                    if record["CIPCODE"] in analyst.FIELDS:
                        funnel["then_target_fields"] += 1
    assert len(grid) == 28 and funnel["then_target_fields"] == len(rows)
    with (out / "campus-field.tsv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow("group UNITID INSTNM OPEID6 CIPCODE CREDLEV status raw_token EARN_MDN_5YR csv_row".split())
        writer.writerows(grid)
    summary = {"protocol": "plan.md", "scripts": ["tools/guided.py", "tools/analyst.py compare"],
               "source_metadata": "data/README.md", "source_records": total, "columns": len(header),
               "sequential_filter_counts": {**funnel, "then_reporting": sum(r[8] is not None for r in grid)},
               "missingness": counts, **comparison}
    with (out / "analysis.json").open("x", encoding="utf-8") as stream:
        json.dump(summary, stream, indent=2)
    a, b = [comparison[k] for k in ("all_reporting", "both_subjects")]
    def dollars(v):
        return "Unavailable" if v is None else f"${v:,.0f}" if v == int(v) else f"${v:,.2f}"
    lines = ["# Five-year earnings after a bachelor's degree", "",
             "All amounts are annual earnings in 2024 US dollars. Each reporting campus has equal weight.", "",
             "| Sample | Subject | Ivy n | Ivy median | Public n | Public median | Ivy minus public |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for label, sample in [("All reporting", a), ("Reporting both", b)]:
        for field, name in zip(analyst.FIELDS, ["Economics", "General Psychology"]):
            s = sample[field]
            lines.append(f"| {label} | {name} | {s['Ivy']['n']} | {dollars(s['Ivy']['median'])} | "
                         f"{s['public']['n']} | {dollars(s['public']['median'])} | {dollars(s['gap'])} |")
        h = sample["headline"]
        direction = "Coverage is insufficient." if h is None else (
            "The observed gap is larger in Economics." if h > 0 else
            "The observed gap is larger in General Psychology." if h < 0 else "The observed gaps are equal.")
        lines.append(f"| {label} | **Economics gap minus Psychology gap** | | | | | **{dollars(h)}** |")
        if label == "All reporting":
            primary = direction
    lines += ["", f"All reporting campuses: {primary} Common campuses: {direction}", "",
              "The estimates describe selected programs and federally aided graduates working and no longer enrolled. "
              "Ohio State Psychology shares an earnings figure with four external branches. Only the selected main campus counts. "
              "The comparison cannot establish causal effects, admissions chances, tuition value or an individual return.", "",
              "[Source, cohort and dictionary](../../data/README.md) · [Frozen rules](../../plan.md) · "
              "[Analysis script](../../tools/guided.py) · [Counts and included campuses](analysis.json)"]
    with (out / "report.md").open("x", encoding="utf-8") as stream:
        stream.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
