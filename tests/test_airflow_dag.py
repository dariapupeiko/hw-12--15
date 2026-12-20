import pytest


def test_airflow_dag_structure():
    pytest.importorskip("airflow")
    from airflow.models import DagBag
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    bag = DagBag(dag_folder=str(root / "hw15/dags"), include_examples=False)
    assert not bag.import_errors
    dag = bag.dags.get("wine_measurements_etl")
    assert dag is not None
    assert set(dag.task_ids) == {"wait_for_file", "extract", "transform", "load"}
    assert dag.get_task("wait_for_file").downstream_task_ids == {"extract"}
    assert dag.get_task("extract").downstream_task_ids == {"transform"}
    assert dag.get_task("transform").downstream_task_ids == {"load"}
