"""Independent frozen Scorecard analysis. Run 'check' before 'compare'."""
import argparse
import csv
import hashlib
import io
import json
import re
import statistics
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    "Ivy": "217156 190150 190415 182670 166027 186131 215062 130794".split(),
    "public": "145637 163286 170976 174066 204796 240444".split(),
}
FIELDS = {"Economics": "4506", "General Psychology": "4201"}
METRIC = "EARN_MDN_5YR"
MEMBER = "Most-Recent-Cohorts-Field-of-Study.csv"
EXPECTED = {
    "raw/Most-Recent-Cohorts-Field-of-Study_10152026.zip": "d42cd9ec5ffb4868e0f87f988fdbe10dc6c78adf427f9f6e5026a706d715be06",
    "docs/dictionary.xlsx": "8d258487f252aedc8c87bace61556446d49245bfe374734548bd861118e5cc4c",
    "docs/FieldOfStudyDataDocumentation.pdf": "2afd04a36d884be04082ed450af060cdbe7d3a35d674c07c10c1c5b3dff3ba43",
}


def decode(token):
    if token in ("", "NULL", "NA"):
        return "missing", None
    if token in ("PS", "PrivacySuppressed"):
        return "suppressed", None
    if re.fullmatch(r"[0-9]+", token):
        return "reported", int(token)
    raise ValueError(f"Unknown earnings token {token!r}")


def scan():
    for path, digest in EXPECTED.items():
        with (ROOT / "data" / path).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(path)
    campuses = set(GROUPS["Ivy"] + GROUPS["public"])
    identity, rows = {}, {}
    entities = defaultdict(list)
    with zipfile.ZipFile(ROOT / "data" / next(iter(EXPECTED))) as archive:
        if archive.namelist() != [MEMBER]:
            raise ValueError("Unexpected archive members")
        with archive.open(MEMBER) as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != "2559922449453b6cc137c65d1a4e84c3202c89617b955b60c34ea6cefb89c6cc":
                raise ValueError("CSV checksum")
        with archive.open(MEMBER) as stream:
            reader = csv.reader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""))
            header = next(reader)
            unit, name, control, ope, field, cred, metric = map(header.index, (
                "UNITID", "INSTNM", "CONTROL", "OPEID6", "CIPCODE", "CREDLEV", METRIC))
            for record, row in enumerate(reader, 2):
                if len(row) != len(header):
                    raise ValueError(f"Malformed record {record}")
                campus, subject = row[unit], row[field]
                if campus in campuses:
                    entry = (row[name], row[control], row[ope])
                    sector = "Private, nonprofit" if campus in GROUPS["Ivy"] else "Public"
                    if identity.setdefault(campus, entry) != entry or entry[1] != sector or not re.fullmatch(r"[0-9]{6}", entry[2]):
                        raise ValueError(f"Campus identity {campus}")
                if subject not in FIELDS.values() or row[cred] != "3":
                    continue
                entities[row[ope], subject].append((campus, row[metric]))
                if campus in campuses:
                    key = campus, subject
                    if key in rows:
                        raise ValueError(f"Duplicate key {key}")
                    rows[key] = (*decode(row[metric]), record, row[metric])
    if set(identity) != campuses or len({v[2] for v in identity.values()}) != len(campuses):
        raise ValueError("Missing or shared campus reporting identity")
    shared = {}
    for campus, subject in rows:
        others = [r for r in entities[identity[campus][2], subject] if r[0] != campus]
        if others:
            shared[f"{campus}/{subject}"] = len(others)
    sample = next(k for k in rows if k == ("130794", "4506"))
    audit = dict(records=record-1, columns=len(header), target_keys=len(rows), campuses=len(identity),
                 campus_names=[identity[c][0] for group in GROUPS.values() for c in group],
                 external_branches=shared, example=dict(campus=sample[0], field=sample[1], credential="3",
                 csv_record=rows[sample][2], token=rows[sample][3], metric=METRIC))
    return rows, audit


def summarize(rows, common):
    fields = {}
    for field, cip in FIELDS.items():
        groups = {}
        for group, campuses in GROUPS.items():
            values, excluded = [], Counter()
            for campus in campuses:
                state, value, *_ = rows.get((campus, cip), ("absent", None))
                if state != "reported":
                    excluded[state] += 1
                elif common and any(rows.get((campus, c), ("absent",))[0] != "reported" for c in FIELDS.values()):
                    excluded["other field unavailable"] += 1
                else:
                    values.append(value)
            groups[group] = dict(count=len(values), total=len(campuses), excluded=dict(excluded),
                                 median=statistics.median(values) if len(values) >= 3 else None)
        ivy, public = (groups[g]["median"] for g in GROUPS)
        fields[field] = dict(groups=groups, gap=ivy-public if None not in (ivy, public) else None)
    econ, psych = (s["gap"] for s in fields.values())
    return dict(fields=fields, headline=econ-psych if None not in (econ, psych) else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "compare"))
    parser.add_argument("--output", type=Path, help="Fresh destination for a comparison rerun")
    args = parser.parse_args()
    rows, audit = scan()
    if args.action == "check":
        print(json.dumps(audit, indent=2))
    else:
        result = dict(primary=summarize(rows, False), common_campus=summarize(rows, True),
                      source_counts={k: audit[k] for k in ("records", "columns", "target_keys", "campuses", "external_branches")},
                      code="src/autonomous.py", release="2026-10-15", metric=METRIC,
                      choices=["Stream the authenticated original CSV from its ZIP.",
                               "Use every eligible campus once per subject and retain numeric zero.",
                               "Use within-group paired availability for sensitivity and require three campuses per median."])
        dest = args.output or ROOT / "results/autonomous/result.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
