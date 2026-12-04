"""Loads real submission records from the SQLite database for ML model training."""
import pandas as pd
from database import fetch_training_records

FEATURES = [
    "test_pass_rate", "runtime_score", "loop_count", "function_count",
    "conditional_count", "complexity_score", "naming_score",
    "docstring_score", "comment_score", "syntax_valid",
]

def load_real_training_data():
    records = fetch_training_records()
    if not records:
        return pd.DataFrame(columns=FEATURES + ["skill_level"])
    df = pd.DataFrame(records)
    for col in FEATURES:
        if col not in df.columns:
            df[col] = 0.0
    return df[FEATURES + ["skill_level"]].dropna().reset_index(drop=True)
