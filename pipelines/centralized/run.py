import argparse, time, platform
from pathlib import Path
from common.data import load_split, make_model, score_model
from common.telemetry import snapshot
from benchmarking.save_result import save_result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--drop", nargs="*", default=[])
    args = ap.parse_args()
    X_train, X_test, y_train, y_test = load_split(args.target, args.drop)
    model = make_model(X_train)
    mem0 = snapshot()
    t0 = time.perf_counter()
    model.fit(X_train, y_train)
    fit_ms = (time.perf_counter()-t0)*1000
    t1 = time.perf_counter()
    metrics = score_model(model, X_test, y_test)
    infer_ms = (time.perf_counter()-t1)*1000
    row = {"pipeline":"A_centralized", "timestamp":time.time(),
           "rows_test":len(X_test), "fit_ms":fit_ms, "inference_ms":infer_ms,
           "latency_ms_per_record":infer_ms/max(1,len(X_test)),
           "throughput_records_sec":len(X_test)/(infer_ms/1000) if infer_ms else 0,
           **mem0, **metrics, "python":platform.python_version()}
    save_result(row)
    print(row)
if __name__ == "__main__": main()
