"""Read paper-reported counts and results separately from newly generated experiments."""
import csv
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def read_claims(path=ROOT/"data/paper_claims.csv"):
    with Path(path).open(encoding="utf-8",newline="") as h:
        reader=csv.DictReader(h)
        if set(reader.fieldnames or []) != {"claim_id","measure","low","high","unit","page","qualifier"}:
            raise ValueError("invalid evidence schema")
        rows=list(reader)
    if not rows: raise ValueError("empty evidence register")
    seen=set()
    for r in rows:
        if not r["claim_id"] or r["claim_id"] in seen or not r["qualifier"] or not r["measure"]:
            raise ValueError("missing or duplicate claim")
        seen.add(r["claim_id"])
        lo,hi=float(r["low"]),float(r["high"])
        if not math.isfinite(lo) or not math.isfinite(hi) or not 0<=lo<=hi:
            raise ValueError("invalid paper range")
        if r["page"] not in {"86","93","94"} or r["unit"] not in {"records","percent","days"}:
            raise ValueError("invalid evidence metadata")
        if r["unit"]=="percent" and hi>100:
            raise ValueError("invalid percentage")
        r.update(low=lo,high=hi,status="paper_reported_not_revalidated")
    return rows
