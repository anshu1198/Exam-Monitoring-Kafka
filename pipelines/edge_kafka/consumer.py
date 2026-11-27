import argparse
import time
import platform
import pandas as pd

from common.data import load_split, make_model
from common.kafka_utils import make_consumer
from common.telemetry import snapshot
from benchmarking.save_result import save_result
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--drop", nargs="*", default=[])
    args = ap.parse_args()

    X_train, X_test, y_train, y_test = load_split(args.target, args.drop)

    model = make_model(X_train)
    model.fit(X_train, y_train)

    c = make_consumer(
        "exam-events-c",
        "benchmark-C-" + args.run_id
    )

    preds, ys, lat = [], [], []
    start = None
    snap = snapshot()

    for m in c:
        v = m.value

        if v.get("run_id") != args.run_id:
            continue

        if start is None:
            start = time.perf_counter()

        pred = model.predict(pd.DataFrame([v["features"]]))[0]

        lat.append((time.time_ns() - v["created_ns"]) / 1e6)
        preds.append(pred)
        ys.append(v["label"])

        if len(ys) >= len(X_test):
            break

    elapsed = time.perf_counter() - start if start else 0
    c.close()

    if len(ys) != len(X_test):
        raise RuntimeError(
            f"Expected {len(X_test)} events, received {len(ys)}"
        )

    row = {
        "pipeline": "C_edge_feature_kafka_corrected",
        "run_id": args.run_id,
        "rows_test": len(ys),
        "timestamp": time.time(),
        "end_to_end_latency_mean_ms": sum(lat) / len(lat),
        "end_to_end_latency_p95_ms": sorted(lat)[int(.95 * (len(lat)-1))],
        "throughput_records_sec": len(ys) / elapsed if elapsed else 0,
        **snap,
        "accuracy": accuracy_score(ys, preds),
        "precision": precision_score(ys, preds, zero_division=0),
        "recall": recall_score(ys, preds, zero_division=0),
        "f1": f1_score(ys, preds, zero_division=0),
        "python": platform.python_version()
    }

    save_result(row)
    print(row)

if __name__ == "__main__":
    main()