import argparse
import pandas as pd
from fairlearn.metrics import MetricFrame, false_positive_rate, false_negative_rate
from sklearn.metrics import accuracy_score

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--csv",required=True)
    ap.add_argument("--label",required=True)
    ap.add_argument("--prediction",required=True)
    ap.add_argument("--group",required=True)
    a=ap.parse_args()
    df=pd.read_csv(a.csv)
    frame=MetricFrame(
        metrics={"accuracy":accuracy_score,
                 "false_positive_rate":false_positive_rate,
                 "false_negative_rate":false_negative_rate},
        y_true=df[a.label],y_pred=df[a.prediction],
        sensitive_features=df[a.group])
    print("Metrics by group/condition:")
    print(frame.by_group)
    print("\nAbsolute group differences:")
    print(frame.difference())
    print("\nCounts:")
    print(df[a.group].value_counts(dropna=False))
if __name__=="__main__":main()
