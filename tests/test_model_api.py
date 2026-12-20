from fastapi.testclient import TestClient

from wine_mlops import api
from wine_mlops.model import train


def test_train_creates_artifact(tmp_path):
    result = train(tmp_path / "model.joblib")
    assert result["train_rows"] + result["test_rows"] == 178
    assert 0.0 <= result["accuracy"] <= 1.0
    assert (tmp_path / "model.joblib").exists()


def test_health_without_model_is_unavailable(monkeypatch, tmp_path):
    api.artifact.cache_clear()
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "missing.joblib"))
    client = TestClient(api.app)
    assert client.get("/health").status_code == 503
    api.artifact.cache_clear()


def test_authenticated_prediction_and_batch_limit(monkeypatch, tmp_path):
    model_path = tmp_path / "wine.joblib"
    train(model_path)
    secret_path = tmp_path / "api-key"
    secret_path.write_text("local-test-key", encoding="utf-8")
    monkeypatch.setenv("MODEL_PATH", str(model_path))
    monkeypatch.setenv("API_KEY_FILE", str(secret_path))
    monkeypatch.setenv("MAX_BATCH", "1")
    api.artifact.cache_clear()
    client = TestClient(api.app)
    sample = [14.2, 1.7, 2.4, 15.6, 127, 2.8, 3.0, 0.28, 2.2, 5.6, 1.04, 3.9, 1065]
    payload = {"features": [sample]}
    assert client.get("/health").status_code == 200
    assert client.post("/predict", json=payload).status_code == 401
    response = client.post(
        "/predict", json=payload, headers={"X-API-Key": "local-test-key"}
    )
    assert response.status_code == 200
    assert response.json()["classes"][0] in {"class_0", "class_1", "class_2"}
    too_many = {"features": [sample, sample]}
    assert client.post(
        "/predict", json=too_many, headers={"X-API-Key": "local-test-key"}
    ).status_code == 413
    invalid = {"features": [[1.0, 2.0]]}
    assert client.post(
        "/predict", json=invalid, headers={"X-API-Key": "local-test-key"}
    ).status_code == 422
    api.artifact.cache_clear()
