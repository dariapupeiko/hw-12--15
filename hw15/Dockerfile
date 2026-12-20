FROM apache/airflow:2.10.5-python3.12
USER root
RUN pip install --no-cache-dir pandas apache-airflow-providers-standard
USER airflow
WORKDIR /opt/airflow
COPY --chown=airflow:root src/wine_mlops /opt/airflow/src/wine_mlops
COPY --chown=airflow:root hw15/dags /opt/airflow/dags
COPY --chown=airflow:root hw15/examples/wine_measurements.csv /opt/airflow/examples/wine_measurements.csv
ENV PYTHONPATH=/opt/airflow/src
