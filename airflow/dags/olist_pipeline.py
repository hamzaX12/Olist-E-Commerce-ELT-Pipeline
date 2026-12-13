from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from cosmos import DbtTaskGroup, ExecutionConfig, ProfileConfig, ProjectConfig

VENV = "/home/airflow/dbt_venv/bin"
PROJECT = "/opt/airflow/project"

profile_config = ProfileConfig(
    profile_name="olist_dbt",
    target_name="dev",
    profiles_yml_filepath="/opt/airflow/dbt_profiles/profiles.yml",
)

execution_config = ExecutionConfig(dbt_executable_path=f"{VENV}/dbt")

with DAG(
    dag_id="olist_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="0 6 * * *",
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=2)},
    tags=["olist", "snowflake", "dbt", "cosmos"],
) as dag:

    load_raw = BashOperator(
        task_id="load_raw",
        bash_command=f"cd {PROJECT} && {VENV}/python load_raw.py",
    )

    dbt_models = DbtTaskGroup(
        group_id="dbt",
        project_config=ProjectConfig(f"{PROJECT}/olist_dbt"),
        profile_config=profile_config,
        execution_config=execution_config,
    )

    load_raw >> dbt_models