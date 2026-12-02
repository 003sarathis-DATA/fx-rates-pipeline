# the tools we need
from datetime import datetime, timedelta
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

# the DAG: the plan with its name, start date and schedule
with DAG(
    dag_id="daily_rates_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
) as dag:

    # task 1: run the fetch script
    fetch = BashOperator(
        task_id="fetch",
        bash_command="python /work/fetch_rates.py",
    )

    # task 2: run the Spark job that calculates and loads
    load = BashOperator(
        task_id="load",
        bash_command="python /work/weekly_job.py",
    )
        # task 3: check the data that was just loaded
    check = BashOperator(
        task_id="check",
        bash_command="python /work/check_rates.py",
    )

    # the order: fetch first, then load
    fetch >> load >> check