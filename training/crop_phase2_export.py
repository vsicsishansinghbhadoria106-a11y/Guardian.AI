"""Join the public v1 and v2 ledgers after inference. No private API payloads."""
import csv
from pathlib import Path

from .crop_phase2_review import cases, fresh, ROOT


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def combine():
    reports = ROOT/"verified-reports"
    old = read(Path("CROP_EXTERNAL_TEST_RESULTS.csv"))
    previous = {r["id"]:r for r in old}
    results = read(reports/"development.csv")+read(reports/"fresh.csv")
    expected = [row for _,row in cases()]+[row for _,row in fresh()]
    if len(old)!=len(previous) or set(previous)!={r["id"] for _,r in cases()}:
        raise ValueError("Invalid baseline")
    if len(results)!=len(expected) or len({r["sha256"] for r in results})!=len(results):
        raise ValueError("Incomplete or duplicate ledger")
    for case,row in zip(expected,results,strict=True):
        base=previous.get(case["id"])
        if (any(row[k]!=v for k,v in case.items()) or base and base["sha256"]!=case["sha256"]):
            raise ValueError("Reference or photograph mismatch")
        if row["study"]=="rejection":
            if row["crop_result"]!="rejected" or float(row["api_seconds"]):
                raise ValueError("Negative input leakage")
        elif row["consistency"]!="PDF and chat checked" and row["health"]:
            raise ValueError("Unverified report")
        for col in ("predicted_crop","health","predicted_condition","crop_result","health_result"):
            row["baseline_"+col] = base[col] if base else ""
        if any(value.lstrip().startswith(("=", "+", "-", "@")) for value in row.values()):
            raise ValueError("Unexpected spreadsheet control prefix")
    return results


if __name__=="__main__":
    rows=combine()
    with (ROOT/"verified-reports"/"comparison.csv").open("x",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print("verified rows",len(rows))
