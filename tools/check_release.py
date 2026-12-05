"""Inspect tracked files, local Markdown destinations and submission ZIP entries."""
import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from zipfile import ZipFile

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("--zip",type=Path)
args=parser.parse_args()
files=subprocess.check_output(["git","ls-files","-z"],cwd=root).decode().strip("\0").split("\0")
required={"AGENTS.md","README.md","plan.md","questions.md","mistakes.md","submission/analysis.md","submission/reflection.md",
          ".agents/skills/scorecard-analyst/SKILL.md","verification/manual.tsv","verification/manual-checked.xlsx",
          "verification/sql-audit.json","verification/human-evidence.txt","results/autonomous/result.json",
          "results/autonomous/session.md","results/guided/analysis.json","results/guided/campus-field.tsv",
          "data/raw/Most-Recent-Cohorts-Field-of-Study_10152026.zip",*(f"evaluation/q{i}.json" for i in range(1,6))}
assert required<=set(files),required-set(files)
links=0
for name in files:
    path=root/name
    assert path.stat().st_size<100*1024**2,name
    assert not name.endswith(".csv") and path.name not in (".env","id_rsa","id_ed25519"),name
    if path.suffix not in {".md",".json",".py",".tsv",".txt"}:
        continue
    text=path.read_text(encoding="utf-8-sig")
    assert not re.search(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9_-]{30,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----)",text),name
    if path.suffix==".md":
        assert not re.search(r"(?im)^\s*(?:TODO|TBD|FIXME)\b",text),name
        for match in re.finditer(r"\[[^\]\n]+\]\((?:<([^>]+)>|([^ )\n]+))\)",text):
            dest=match[1] or match[2]
            if dest.startswith(("https://","http://","#")):
                continue
            # Historical transcripts retain the original absolute workstation links.
            prefix="C:/Users/samue/OneDrive/Documenti/ChatGPT/AI project/"
            target=root/dest[len(prefix):] if dest.startswith(prefix) else path.parent/dest
            assert target.exists(),(name,dest)
            links+=1
if args.zip:
    with ZipFile(args.zip) as z:
        assert {n for n in z.namelist() if not n.endswith("/")}==set(files)
        assert z.testzip() is None
        for name in files:
            blob=subprocess.check_output(["git","rev-parse","HEAD:"+name],cwd=root,text=True).strip()
            with z.open(name) as stream:
                h=hashlib.sha1(f"blob {z.getinfo(name).file_size}\0".encode())
                while chunk:=stream.read(1024*1024):
                    h.update(chunk)
            assert h.hexdigest()==blob,name
print(f"{len(files)} tracked files; {links} local Markdown links resolved; required artifacts, size and credential-pattern checks passed.")
