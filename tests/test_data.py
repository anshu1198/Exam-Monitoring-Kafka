"""Unit tests for dataset loading, pipeline model training, and scoring."""

import pytest
import numpy as np
import pandas as pd
from common.data import make_model, score_model


def test_make_model_and_score():
    # Create synthetic test dataset matching proctoring feature shape
    np.random.seed(42)
    n_samples = 100
    df = pd.DataFrame({
        "num_feature_1": np.random.randn(n_samples),
        "num_feature_2": np.random.uniform(10, 50, n_samples),
        "cat_feature_1": np.random.choice(["forward", "left", "right"], n_samples),
        "cat_feature_2": np.random.choice(["center", "up", "down"], n_samples),
    })
    y = pd.Series(np.random.choice([0, 1], n_samples))

    model = make_model(df)
    assert model is not None

    # Fit model
    model.fit(df, y)

    # Score model
    scores = score_model(model, df, y)
    assert "accuracy" in scores
    assert "precision" in scores
    assert "recall" in scores
    assert "f1" in scores
    assert "roc_auc" in scores

    assert 0.0 <= scores["accuracy"] <= 1.0
    assert 0.0 <= scores["f1"] <= 1.0
