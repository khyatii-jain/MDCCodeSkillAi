from pathlib import Path
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from dataset import FEATURES, load_real_training_data

MODEL_PATH = Path(__file__).parent / "ml" / "model.joblib"

FEATURE_LABELS = {
    "test_pass_rate": "Test Pass Rate",
    "runtime_score": "Runtime Efficiency",
    "loop_count": "Loop Count",
    "function_count": "Function Modularity",
    "conditional_count": "Conditional Branches",
    "complexity_score": "Control-Flow Simplicity",
    "naming_score": "Variable Naming Quality",
    "docstring_score": "Docstring Presence",
    "comment_score": "Inline Comments",
    "syntax_valid": "Valid Syntax",
}


def extract_feature_importances(model):
    if not hasattr(model, "feature_importances_"):
        return []
    pairs = [
        {
            "feature": feat,
            "label": FEATURE_LABELS.get(feat, feat),
            "importance": round(float(imp) * 100, 1),
        }
        for feat, imp in zip(FEATURES, model.feature_importances_)
    ]
    return sorted(pairs, key=lambda x: x["importance"], reverse=True)


def train_model():
    df = load_real_training_data()
    if len(df) < 6 or df["skill_level"].nunique() < 2:
        raise RuntimeError("Insufficient database records to train the skill classifier.")
    X = df[FEATURES]
    y = df["skill_level"]
    can_stratify = y.value_counts().min() >= 2 and len(df) >= 10
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y if can_stratify else None
    )
    model = RandomForestClassifier(n_estimators=150, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)
    accuracy = accuracy_score(y_test, model.predict(X_test))
    importances = extract_feature_importances(model)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({
        "model": model,
        "accuracy": float(accuracy),
        "sample_count": len(df),
        "feature_importances": importances,
    }, MODEL_PATH)
    return model, float(accuracy), len(df), importances


def load_model(force_retrain=False):
    if MODEL_PATH.exists() and not force_retrain:
        payload = joblib.load(MODEL_PATH)
        if isinstance(payload, dict) and "model" in payload:
            m = payload["model"]
            imps = payload.get("feature_importances") or extract_feature_importances(m)
            return m, payload.get("accuracy"), payload.get("sample_count", 0), imps
        return payload, None, 0, extract_feature_importances(payload)
    return train_model()
