from pathlib import Path
import pandas as pd
p = Path("datasets/raw/proctoring.csv")
if not p.exists():
    raise SystemExit("Place downloaded CSV at datasets/raw/proctoring.csv first.")
df = pd.read_csv(p)
print("Shape:", df.shape)
print("\nColumns and dtypes:")
print(df.dtypes.to_string())
print("\nMissing values:")
print(df.isna().sum().to_string())
print("\nCandidate low-cardinality columns:")
for c in df.columns:
    if df[c].nunique(dropna=True) <= 10:
        print(f"- {c}: {df[c].value_counts(dropna=False).head(10).to_dict()}")
print("\nInspect documentation and choose the target column manually.")
