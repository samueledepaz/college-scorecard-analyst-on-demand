"""Fresh relational audit. Reads the release and checks both saved runs. Python 3.11+, openpyxl."""
import csv
import hashlib
import io
import json
import sqlite3
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {"Ivy": "217156 190150 190415 182670 166027 186131 215062 130794".split(),
          "public": "145637 163286 170976 174066 204796 240444".split()}
NAMES = {"4506": "Economics", "4201": "General Psychology"}


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def equal(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: observed {actual!r}, expected {expected!r}")


def verify_grid(db, grid):
    ref = {(u, f): (s, t or "", str(v) if v is not None else "", str(n) if n else "")
           for u, f, s, t, v, n in db.execute("select u,f,state,token,v,n from cells")}
    got = {(r["UNITID"],r["CIPCODE"]): (r["status"],r["raw_token"],r["EARN_MDN_5YR"],r["csv_row"]) for r in grid}
    equal("unique campus-field rows", len(grid), len(got))
    equal("campus-field keys", set(got), set(ref))
    for key in ref:
        equal(str(key), got[key], ref[key])


def run():
    archive = ROOT / "data/raw/Most-Recent-Cohorts-Field-of-Study_10152026.zip"
    with archive.open("rb") as stream:
        equal("ZIP SHA256", hashlib.file_digest(stream,"sha256").hexdigest(),
              "d42cd9ec5ffb4868e0f87f988fdbe10dc6c78adf427f9f6e5026a706d715be06")
    db = sqlite3.connect(":memory:")
    db.executescript("""
    create table campus(u text primary key, grp text);
    create table source(u text, name text, ope text, sector text, f text, label text,
                        lev text, credential text, token text, n integer);
    """)
    db.executemany("insert into campus values (?,?)", [(u,g) for g,ids in GROUPS.items() for u in ids])
    with ZipFile(archive) as z, z.open("Most-Recent-Cohorts-Field-of-Study.csv") as data:
        reader = csv.reader(io.TextIOWrapper(data, encoding="utf-8-sig", newline=""))
        header = next(reader)
        indexes = [header.index(c) for c in "UNITID INSTNM OPEID6 CONTROL CIPCODE CIPDESC CREDLEV CREDDESC EARN_MDN_5YR".split()]
        db.executemany("insert into source values (?,?,?,?,?,?,?,?,?,?)",
                       ([r[i] for i in indexes]+[n] for n,r in enumerate(reader,2)))
    db.executescript("""
    create index program on source(u,f,lev);
    create view cells as
    with targets(f) as (values ('4506'),('4201')),
    joined as (select c.*,t.f,s.token,s.n,
      case when s.n is null then 'absent' when token in ('','NULL','NA') then 'missing'
           when token in ('PS','PrivacySuppressed') then 'suppressed'
           when token not glob '*[^0-9]*' then case when cast(token as integer)=0 then 'zero' else 'numeric' end
           else 'invalid' end state
      from campus c cross join targets t left join source s on s.u=c.u and s.f=t.f and s.lev='3')
    select *,case when state in ('numeric','zero') then cast(token as integer) end v from joined;
    """)
    check = read("logs/source-check.json")
    g = read("results/guided/analysis.json")
    a = read("results/autonomous/result.json")
    identities = {u:[name,ope,sector] for u,name,ope,sector in db.execute(
        "select distinct u,name,ope,sector from source join campus using(u)")}
    equal("identities",identities,check["campuses"])
    equal("distinct selected reporting IDs",len({x[1] for x in identities.values()}),14)
    labels = list(db.execute("select distinct label,credential from source join campus using(u) where lev='3' and f in ('4506','4201') order by label"))
    equal("program labels",labels,[("Economics.","Bachelor's Degree"),("Psychology, General.","Bachelor's Degree")])
    equal("shared external programs",list(db.execute("""select distinct s.u from source s where s.ope='003090'
        and f='4201' and lev='3' and s.u!='204796' order by s.u""")),[(x,) for x in check["other_UNITIDs_sharing_field_reporting_ID"]["204796/4201"]])
    funnel = [db.execute(q).fetchone()[0] for q in ["select count(*) from source","select count(*) from source join campus using(u)",
             "select count(*) from source join campus using(u) where lev='3'","select count(n) from cells","select count(v) from cells"]]
    equal("filter counts",funnel,[g["source_records"],*[g["sequential_filter_counts"][k] for k in ("selected_campuses","then_bachelor","then_target_fields","then_reporting")]])
    with (ROOT/"results/guided/campus-field.tsv").open(encoding="utf-8",newline="") as stream:
        grid=list(csv.DictReader(stream,delimiter="\t"))
    verify_grid(db,grid)
    statuses = list(db.execute("select grp,f,state,count(*) from cells group by grp,f,state order by grp,f,state"))
    for grp,f,state,n in statuses:
        equal("status count",n,g["missingness"][grp+"/"+f][state])
    dictionary = load_workbook(ROOT/"data/docs/dictionary.xlsx",read_only=True)
    cohort = dictionary["FieldOfStudy_Cohort_Map"]
    equal("cohort map column",cohort["K1"].value,"FieldOfStudyMostRecent datafile")
    equal("cohort variable",cohort["A164"].value,"EARN_MDN_5YR")
    equal("cohort and dollars",cohort["K164"].value,"Treasury AY2016-2017, AY2017-2018 pooled earnings cohort measured in CY2022, CY2023, inflation adjusted to 2024 dollars")
    definition = dictionary["FieldOfStudy_Data_Dictionary"]
    equal("dictionary metric",definition["E178"].value,"EARN_MDN_5YR")
    equal("time and eligibility",definition["A178"].value,"Median earnings of graduates working and not enrolled 5 years after completing")
    samples = {}
    for guided,auto,both in [("all_reporting","primary",0),("both_subjects","common_campus",1)]:
        summaries = {}
        for f,name in NAMES.items():
            summary = {}
            for grp in GROUPS:
                sql = """select u,v,row_number() over(order by v,u) pos,count(*) over() size from cells
                    where v is not null and f=? and grp=? and (?=0 or u in
                    (select u from cells group by u having count(v)=2))"""
                ids = sorted(row[0] for row in db.execute(sql,(f,grp,both)))
                med = db.execute("select case when max(size)>=3 then avg(v) end from ("+sql+
                                 ") where pos in ((size+1)/2,(size+2)/2)",(f,grp,both)).fetchone()[0]
                guided_group=g[guided][f][grp]
                autonomous=a[auto]["fields"][name]["groups"][grp]
                equal("included campuses",ids,sorted(guided_group["included"]))
                equal("guided n and median",(len(ids),med),(guided_group["n"],guided_group["median"]))
                equal("autonomous n and median",(len(ids),med),(autonomous["count"],autonomous["median"]))
                summary[grp]={"ids":ids,"n":len(ids),"median":med}
            gap = summary["Ivy"]["median"]-summary["public"]["median"]
            equal("guided gap",gap,g[guided][f]["gap"])
            equal("autonomous gap",gap,a[auto]["fields"][name]["gap"])
            summaries[f]={**summary,"gap":gap}
        headline=summaries["4506"]["gap"]-summaries["4201"]["gap"]
        equal("guided headline",g[guided]["headline"],headline)
        equal("autonomous headline",a[auto]["headline"],headline)
        samples[guided]={**summaries,"headline":headline}
    excel=ROOT/"verification/manual-checked.xlsx"
    cached=load_workbook(excel,read_only=True,data_only=True).active["L2"].value
    formula=load_workbook(excel,read_only=True).active["L2"].value
    primary=samples["all_reporting"]["headline"]
    equal("Excel L2",cached,primary)
    equal("reported Excel result",38144,primary)
    corrupt=[dict(r) for r in grid]
    next(r for r in corrupt if r["status"]=="suppressed").update(status="zero",EARN_MDN_5YR="0",raw_token="0")
    detections={}
    for label,check_bad in [("suppression replaced by zero",lambda:verify_grid(db,corrupt)),
                            ("reversed subtraction",lambda:equal("guided headline",-g["all_reporting"]["headline"],primary))]:
        try:
            check_bad()
        except ValueError as exc:
            detections[label]=str(exc)
        else:
            raise RuntimeError("Missed mutation "+label)
    return dict(source_counts=funnel,identities=identities,program_labels=labels,cohort=cohort["K164"].value,
                metric=definition["A178"].value,status_counts=statuses,samples=samples,
                yale_lookup=db.execute("select n,v from cells where u='130794' and f='4506'").fetchone(),
                human_excel=cached,formula=formula,mutations_detected=detections)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
