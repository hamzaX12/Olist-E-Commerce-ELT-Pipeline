FROM apache/airflow:2.10.5-python3.11

USER airflow

# dbt + Snowflake connector in their own virtualenv (avoids conflicts with Airflow)
RUN python -m venv /home/airflow/dbt_venv \
 && /home/airflow/dbt_venv/bin/pip install --no-cache-dir \
    dbt-snowflake "snowflake-connector-python[pandas]"

# Cosmos in Airflow's own environment, with Airflow pinned to 2.10.5
RUN pip install --no-cache-dir "apache-airflow==2.10.5" astronomer-cosmos \
    --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt"