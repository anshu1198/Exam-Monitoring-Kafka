from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]

def load_split(target, drop=None):
    path = ROOT / "datasets" / "raw" / "proctoring.csv"
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}. Download it; see README.md.")
    df = pd.read_csv(path)
    if target not in df.columns:
        raise ValueError(f"Target '{target}' not found. Columns: {list(df.columns)}")
    y = df[target]
    X = df.drop(columns=[target] + (drop or []), errors="ignore")
    if y.isna().any():
        keep = y.notna()
        X, y = X.loc[keep], y.loc[keep]
    if y.nunique() != 2:
        raise ValueError("This starter expects a binary target. Adapt metrics for multiclass labels.")
    stratify = y if y.value_counts().min() >= 2 else None
    return train_test_split(X, y, test_size=0.2, random_state=42, stratify=stratify)

def make_model(X):
    numeric = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    num_pipe = Pipeline([("imputer", SimpleImputer(strategy="median"))])
    cat_pipe = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                         ("onehot", OneHotEncoder(handle_unknown="ignore"))])
    prep = ColumnTransformer([("num", num_pipe, numeric), ("cat", cat_pipe, categorical)])
    return Pipeline([("prep", prep), ("model", RandomForestClassifier(
        n_estimators=200, random_state=42, class_weight="balanced", n_jobs=-1
    ))])

def score_model(model, X_test, y_test):
    pred = model.predict(X_test)
    result = {
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred, zero_division=0),
        "recall": recall_score(y_test, pred, zero_division=0),
        "f1": f1_score(y_test, pred, zero_division=0),
    }
    try:
        result["roc_auc"] = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    except Exception:
        result["roc_auc"] = float("nan")
    return result
