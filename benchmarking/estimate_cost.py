import argparse, json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--metrics-dir",default="results/metrics")
    a=ap.parse_args()
    p=ROOT/a.metrics_dir/"pipeline_runs.csv"
    rates=json.loads((ROOT/"config/cost_rates.json").read_text())
    if not p.exists():raise SystemExit("No benchmark metrics CSV yet.")
    df=pd.read_csv(p)
    print("Measured benchmark runs:")
    print(df.to_string(index=False))
    if rates["cpu_core_hour_rate"]==0 and rates["memory_gb_hour_rate"]==0:
        print("\nCost not calculated: configure non-zero documented rates in config/cost_rates.json.")
    else:
        print("\nRates configured. Add measured CPU core-hours and memory GB-hours to the run records before reporting monetary cost.")
if __name__=="__main__":main()
