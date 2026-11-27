from pathlib import Path
import csv
ROOT = Path(__file__).resolve().parents[1]
def save_result(row):
    out = ROOT / "results" / "metrics"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "pipeline_runs.csv"
    old=[]
    if path.exists():
        with path.open(newline="", encoding="utf-8") as f:
            old=list(csv.DictReader(f))
    fields=list(dict.fromkeys([k for r in old for k in r] + list(row.keys())))
    with path.open("w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(old); w.writerow(row)
