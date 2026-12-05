"""Build a blank-formula verification sheet directly from the pinned ZIP."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/raw/Most-Recent-Cohorts-Field-of-Study_10152026.zip"
MEMBER = "Most-Recent-Cohorts-Field-of-Study.csv"
IVIES = "217156 190150 190415 182670 166027 186131 215062 130794".split()
PUBLIC = "145637 163286 170976 174066 204796 240444".split()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    path = parser.parse_args().destination
    with ARCHIVE.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != "d42cd9ec5ffb4868e0f87f988fdbe10dc6c78adf427f9f6e5026a706d715be06":
            raise ValueError("Unexpected ZIP hash")
    extracted = {}
    with ZipFile(ARCHIVE) as archive, archive.open(MEMBER) as member:
        records = csv.DictReader(io.TextIOWrapper(member, encoding="utf-8-sig", newline=""))
        for index, record in enumerate(records, 2):
            campus, field = record["UNITID"], record["CIPCODE"]
            if campus not in IVIES + PUBLIC or record["CREDLEV"] != "3" or field not in ("4506", "4201"):
                continue
            token = record["EARN_MDN_5YR"]
            if (campus, field) in extracted:
                raise ValueError("Repeated program")
            if token.isascii() and token.isdecimal():
                amount = int(token)
            elif token in ("", "NA", "NULL", "PS", "PrivacySuppressed"):
                amount = None
            else:
                raise ValueError(f"Unknown token {token!r}")
            extracted[campus, field] = amount, index
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        labels = ["Ivy Economics", "Public Economics", "Ivy General Psychology", "Public General Psychology"]
        writer.writerow(labels + ["Ivy UNITID", "Public UNITID"] + [s + " CSV row" for s in labels])
        for i, ivy in enumerate(IVIES):
            public = PUBLIC[i] if i < len(PUBLIC) else ""
            pairs = [(ivy, "4506"), (public, "4506"), (ivy, "4201"), (public, "4201")]
            cells = [extracted.get(pair, (None, None)) for pair in pairs]
            writer.writerow([v for v, _ in cells] + [ivy, public] + [r for _, r in cells])


if __name__ == "__main__":
    main()
