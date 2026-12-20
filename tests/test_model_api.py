from fastapi.testclient import TestClient
from wine_mlops.api import app
from wine_mlops.model import train

def test_train_creates_artifact(tmp_path):
    result = train(tmp_path / "model.joblib")
    assert result["train_rows"] + result["test_rows"] == 178
    assert 0.0 <= result["accuracy"] <= 1.0
    assert (tmp_path / "model.joblib").exists()

def test_health_without_model_is_unavailable(monkeypatch, tmp_path):
    from wine_mlops import api
    api.artifact.cache_clear()
    monkeypatch.setattr(api, "MODEL_PATH", tmp_path / "missing.joblib")
    client = TestClient(app)
    assert client.get("/health").status_code == 503
    api.artifact.cache_clear()
