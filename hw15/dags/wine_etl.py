"""Daily ETL DAG for date-partitioned wine measurement files."""
from datetime import timedelta
import pendulum
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.standard.sensors.filesystem import FileSensor
from wine_mlops import etl

with DAG(
    dag_id="wine_measurements_etl",
    description="Validate daily wine measurements and load a partitioned SQLite warehouse",
    schedule="@daily",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={"owner": "mlops", "retries": 1, "retry_delay": timedelta(minutes=1)},
    tags=["etl", "wine"],
) as dag:
    wait_for_file = FileSensor(
        task_id="wait_for_file",
        filepath=etl.raw_path("{{ ds_nodash }}").as_posix(),
        mode="reschedule",
        poke_interval=60,
        timeout=3600,
    )
    extract = PythonOperator(task_id="extract", python_callable=etl.extract,
                             op_kwargs={"day": "{{ ds_nodash }}"})
    transform = PythonOperator(task_id="transform", python_callable=etl.transform,
                               op_kwargs={"day": "{{ ds_nodash }}"})
    load = PythonOperator(task_id="load", python_callable=etl.load,
                          op_kwargs={"day": "{{ ds_nodash }}"})
    wait_for_file >> extract >> transform >> load
