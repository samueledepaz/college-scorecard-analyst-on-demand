"""Reproduce the tracked analyses and verification in a fresh directory."""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
def run(*args, capture=False):
    return subprocess.run([sys.executable,*map(str,args)], cwd=ROOT,check=True,
                          capture_output=capture,text=True).stdout

def structured(path):
    if path.suffix==".json":
        return json.loads(path.read_text(encoding="utf-8-sig"))
    return path.read_text(encoding="utf-8-sig").splitlines()

archive=next((ROOT/"data/raw").glob("*.zip"))
with ZipFile(archive) as z:
    member,=z.namelist()
    assert Path(member).name==member
    csv_path=archive.parent/member
    if not csv_path.exists():
        with csv_path.open("xb") as target,z.open(member) as source:
            import shutil
            shutil.copyfileobj(source,target)

with tempfile.TemporaryDirectory() as folder:
    tmp=Path(folder)
    run("tools/guided.py",tmp/"guided")
    run("src/autonomous.py","compare","--output",tmp/"autonomous.json")
    run("tools/manual_extract.py",tmp/"manual.tsv")
    pairs=[(tmp/"guided"/name,ROOT/"results/guided"/name) for name in ("analysis.json","campus-field.tsv","report.md")]
    pairs += [(tmp/"autonomous.json",ROOT/"results/autonomous/result.json"),(tmp/"manual.tsv",ROOT/"verification/manual.tsv")]
    for fresh,original in pairs:
        assert structured(fresh)==structured(original),original
    audit=json.loads(run("tools/audit.py",capture=True))
    assert audit==structured(ROOT/"verification/sql-audit.json")
    run("tools/check_manual.py")
print("Guided grid, report and summaries, autonomous analysis, manual extraction and SQLite audit reproduced.")
