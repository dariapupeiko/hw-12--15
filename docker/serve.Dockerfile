FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
RUN pip install --no-cache-dir fastapi uvicorn scikit-learn joblib pandas pyyaml
COPY src ./src
COPY params.yaml ./
RUN PYTHONPATH=src python -m wine_mlops.model
ENV PYTHONPATH=/app/src MODEL_PATH=/app/models/wine-mlp.joblib
EXPOSE 8000
CMD ["uvicorn", "wine_mlops.api:app", "--host", "0.0.0.0", "--port", "8000"]
