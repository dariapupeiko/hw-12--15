"""Train and persist an MLP on the public scikit-learn Wine dataset."""
from pathlib import Path
import joblib
import yaml
from sklearn.datasets import load_wine
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(__import__("os").environ.get("MODEL_PATH", ROOT / "models/wine-mlp.joblib"))

def train(output: Path = MODEL_PATH) -> dict:
    config = yaml.safe_load((ROOT / "params.yaml").read_text())["model"]
    data = load_wine()
    x_train, x_test, y_train, y_test = train_test_split(
        data.data, data.target, test_size=config["test_size"],
        random_state=config["random_state"], stratify=data.target,
    )
    estimator = make_pipeline(
        StandardScaler(),
        MLPClassifier(hidden_layer_sizes=tuple(config["hidden_layer_sizes"]),
                      max_iter=config["max_iter"], random_state=config["random_state"],
                      early_stopping=True),
    )
    estimator.fit(x_train, y_train)
    score = float(accuracy_score(y_test, estimator.predict(x_test)))
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": estimator, "features": list(data.feature_names),
                 "classes": data.target_names.tolist(), "accuracy": score}, output)
    return {"accuracy": score, "train_rows": len(x_train), "test_rows": len(x_test),
            "features": len(data.feature_names), "classes": data.target_names.tolist()}

if __name__ == "__main__":
    print(train())
