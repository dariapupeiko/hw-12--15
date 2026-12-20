FROM apache/airflow:2.10.5-python3.12
USER airflow
RUN pip install --no-cache-dir \
    --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.12.txt" \
    pandas apache-airflow-providers-standard
WORKDIR /opt/airflow
RUN mkdir -p /opt/airflow/data && chown airflow:root /opt/airflow/data
COPY --chown=airflow:root src/wine_mlops /opt/airflow/src/wine_mlops
COPY --chown=airflow:root hw15/dags /opt/airflow/dags
COPY --chown=airflow:root hw15/examples/wine_measurements.csv /opt/airflow/examples/wine_measurements.csv
ENV PYTHONPATH=/opt/airflow/src
