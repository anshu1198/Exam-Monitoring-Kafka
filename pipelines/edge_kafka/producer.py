import argparse
import time
from common.data import load_split
from common.kafka_utils import make_producer

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--drop", nargs="*", default=[])
    args = ap.parse_args()

    _, X_test, _, y_test = load_split(args.target, args.drop)
    p = make_producer()

    for i, (row, label) in enumerate(
        zip(X_test.to_dict(orient="records"), y_test.tolist())
    ):
        payload = {
            "run_id": args.run_id,
            "event_id": f"edge-{i}",
            "created_ns": time.time_ns(),
            "features": row,
            "label": int(label),
            "payload_type": "features_only",
            "raw_video_included": False
        }
        p.send("exam-events-c", payload)

    p.flush()
    p.close()
    print(f"Published {len(X_test)} feature-only records for {args.run_id}")

if __name__ == "__main__":
    main()