"""Read the pinned College Scorecard CSV. All commands print bounded JSON."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data/raw/Most-Recent-Cohorts-Field-of-Study.csv"
SHA = "2559922449453b6cc137c65d1a4e84c3202c89617b955b60c34ea6cefb89c6cc"
GROUPS = {"Ivy": "217156 190150 190415 182670 166027 186131 215062 130794".split(),
          "public": "145637 163286 170976 174066 204796 240444".split()}
FIELDS = ("4506", "4201")
METRIC = "EARN_MDN_5YR"
COLS = "UNITID OPEID6 INSTNM CONTROL CIPCODE CIPDESC CREDLEV CREDDESC".split() + [METRIC]


def column(n):
    label = ""
    while n:
        n, i = divmod(n - 1, 26)
        label = chr(65 + i) + label
    return label


def value(raw):
    if raw in ("", "NULL", "NA"):
        return "missing", None
    if raw in ("PS", "PrivacySuppressed"):
        return "suppressed", None
    if not raw.isascii() or not raw.isdigit():
        raise ValueError(f"Unexpected earnings token {raw!r}")
    return ("zero" if int(raw) == 0 else "numeric"), int(raw)


def scan(ids, fields, level):
    with CSV.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("CSV differs from the frozen source")
    rows, schools = {}, {}
    peers = defaultdict(set)
    total = 0
    with CSV.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        if len(set(header)) != len(header):
            raise ValueError("Duplicate column names")
        indexes = {c: header.index(c) for c in COLS}
        for total, row in enumerate(reader, 1):
            if len(row) != len(header):
                raise ValueError(f"Wrong column count at record {total}")
            uid, oid = row[indexes["UNITID"]], row[indexes["OPEID6"]]
            field, credential = row[indexes["CIPCODE"]], row[indexes["CREDLEV"]]
            target = field in fields and credential == level
            if target:
                peers[oid, field].add(uid)
            if uid not in ids:
                continue
            identity = (row[indexes["INSTNM"]], oid, row[indexes["CONTROL"]])
            if schools.setdefault(uid, identity) != identity:
                raise ValueError(f"Inconsistent campus identity {uid}")
            if target:
                key = uid, field
                if key in rows:
                    raise ValueError(f"Duplicate key {key}, credential {level}")
                cells = {c: row[i] for c, i in indexes.items()}
                rows[key] = (total + 1, cells, *value(cells[METRIC]))
    if ids - schools.keys():
        raise ValueError(f"Unknown UNITIDs {ids - schools.keys()}")
    report_ids = [s[1] for s in schools.values()]
    if any(not x.isdigit() for x in report_ids) or len(set(report_ids)) != len(report_ids):
        raise ValueError(f"Inspect missing or shared OPEID6 among requested campuses: {schools}")
    shared = {f"{uid}/{f}": sorted(peers[schools[uid][1], f] - {uid})
              for uid, f in rows if len(peers[schools[uid][1], f]) > 1}
    return rows, schools, shared, total, header


def state(rows, uid, field):
    return rows[uid, field][2] if (uid, field) in rows else "absent"


def compare(rows, matched):
    result, gaps = {}, []
    for field in FIELDS:
        groups = {}
        for group, ids in GROUPS.items():
            kept = [u for u in ids if all(state(rows, u, f) in ("numeric", "zero")
                    for f in (FIELDS if matched else [field]))]
            amounts = [rows[u, field][3] for u in kept]
            groups[group] = {"included": kept, "excluded": [u for u in ids if u not in kept],
                             "n": len(kept), "median": median(amounts) if len(kept) >= 3 else None}
        a, b = [v["median"] for v in groups.values()]
        gap = a - b if a is not None and b is not None else None
        result[field] = {**groups, "gap": gap}
        gaps.append(gap)
    result["headline"] = gaps[0] - gaps[1] if None not in gaps else None
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("check", "coverage", "compare"):
        sub.add_parser(name)
    lookup = sub.add_parser("lookup")
    for arg in ("unitid", "cip", "credlev"):
        lookup.add_argument(arg)
    args = parser.parse_args()
    single = args.action == "lookup"
    ids = {args.unitid} if single else set(sum(GROUPS.values(), []))
    fields = [args.cip] if single else FIELDS
    rows, schools, shared, total, header = scan(ids, fields, args.credlev if single else "3")
    if not single:
        for group, units in GROUPS.items():
            if any(schools[u][2] != ("Public" if group == "public" else "Private, nonprofit") for u in units):
                raise ValueError(f"Check control for {group}: {schools}")
    report = {"source": CSV.name, "release": "2026-10-15", "sha256": SHA,
              "other_UNITIDs_sharing_field_reporting_ID": shared}
    if args.action == "check":
        report.update(records=total, columns=len(header), selected_rows=len(rows), campuses=schools)
        sample = next(r for r in rows.values() if r[3] is not None)
        report["original_cells"] = {column(header.index(c)+1)+str(sample[0]): sample[1][c] for c in COLS}
    elif single:
        key = args.unitid, args.cip
        report.update(unitid=args.unitid, cip=args.cip, credential=args.credlev,
                      state=state(rows, *key), record=rows.get(key))
    elif args.action == "coverage":
        report["coverage"] = {f: {g: dict(Counter(state(rows, u, f) for u in units))
                                  for g, units in GROUPS.items()} for f in fields}
    else:
        report.update(all_reporting=compare(rows, False), both_subjects=compare(rows, True))
        report["status_by_campus"] = {u: {f: state(rows, u, f) for f in fields} for u in sorted(ids)}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
