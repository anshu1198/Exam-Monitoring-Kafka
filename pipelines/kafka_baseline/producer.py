import argparse, time
from common.data import load_split
from common.kafka_utils import make_producer

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--drop", nargs="*", default=[])
    args = ap.parse_args()

    _, X, _, y = load_split(args.target, args.drop)
    p = make_producer()

    for i, (row, label) in enumerate(zip(X.to_dict("records"), y.tolist())):
        p.send("exam-events-b", {
            "run_id": args.run_id,
            "event_id": str(i),
            "created_ns": time.time_ns(),
            "features": row,
            "label": int(label)
        })

    p.flush()
    p.close()
    print(f"Published {len(X)} records for {args.run_id}")

if __name__ == "__main__":
    main()