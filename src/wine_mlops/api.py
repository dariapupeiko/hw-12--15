"""Small authenticated inference API."""
import os
from functools import lru_cache
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
import joblib
from wine_mlops.model import MODEL_PATH

app = FastAPI(title="Wine MLP API", version="1.0.0")
class PredictionRequest(BaseModel):
    features: list[list[float]] = Field(min_length=1)
@lru_cache
def artifact():
    path = Path(os.environ.get("MODEL_PATH", MODEL_PATH))
    if not path.exists():
        raise RuntimeError(f"model artifact not found: {path}")
    return joblib.load(path)
@app.get("/health")
def health():
    try:
        info = artifact()
        return {"status": "ok", "model": "wine-mlp", "accuracy": info["accuracy"]}
    except Exception:
        raise HTTPException(status_code=503, detail="model unavailable") from None
@app.post("/predict")
def predict(request: PredictionRequest, x_api_key: str | None = Header(default=None)):
    expected = os.environ.get("API_KEY_FILE")
    if expected:
        try:
            secret = Path(expected).read_text().strip()
        except OSError:
            raise HTTPException(status_code=503, detail="API key secret unavailable") from None
        if not x_api_key or x_api_key != secret:
            raise HTTPException(status_code=401, detail="invalid or missing API key")
    maximum = int(os.environ.get("MAX_BATCH", "32"))
    if len(request.features) > maximum:
        raise HTTPException(status_code=413, detail=f"at most {maximum} rows per request")
    info = artifact()
    try:
        predictions = info["model"].predict(request.features).tolist()
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"classes": [info["classes"][int(i)] for i in predictions]}
