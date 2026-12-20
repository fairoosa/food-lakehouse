import os
import requests
import time

from datetime import datetime, timedelta

from airflow.sdk import DAG
from airflow.providers.standard.operators.python import PythonOperator


def start_pipeline():
    print("Food Lakehouse pipeline started!")

def run_databricks_job():

    host = os.environ["DATABRICKS_HOST"].rstrip("/")
    token = os.environ["DATABRICKS_TOKEN"]
    job_id = int(os.environ["DATABRICKS_JOB_ID"])

    headers = {
        "Authorization": f"Bearer {token}"
        }

    # Step 1: Trigger the Databricks Job
    response = requests.post(
        f"{host}/api/2.1/jobs/run-now",
        headers=headers,
        json={"job_id": job_id},
        timeout=30,
    )

    response.raise_for_status()
    run_id = response.json()["run_id"]

    print("databricks job started")
    print(f"Databricks Run ID: {run_id}")

    # Step 2: Monitor the Databricks Job
    deadline = time.monotonic() + 55 * 60

    while time.monotonic() < deadline:

        response = requests.get(
            f"{host}/api/2.1/jobs/runs/get",
            headers=headers,
            params={"run_id": run_id},
            timeout=30,
        )

        response.raise_for_status()
        state = response.json()["state"]
        print(f"Databricks Job State: {state}")

        lifecycle = state["life_cycle_state"]
        result = state.get("result_state")

        print(
            f"Databricks lifecycle: {lifecycle}, "
            f"result: {result}"
        )

        # Step 3: Check whether the Job finished
        if lifecycle in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):

            if lifecycle == "TERMINATED" and result == "SUCCESS":
                print("Databricks Job completed successfully!")
                return

            raise Exception(
                f"Databricks Job failed. State: {state}"
            )

        time.sleep(30)

    raise TimeoutError(
        f"Databricks Job {run_id} did not finish within 55 minutes."
    )


def finish_pipeline():
    print("Food Lakehouse pipeline completed successfully!")


with DAG(
    dag_id = "food_lakehouse_pipeline",
    start_date = datetime(2026, 12, 1),
    schedule = "@daily",
    catchup = False,
    default_args = {
        "retries":2,
        "retry_delay": timedelta(minutes=2)
    },
    tags = ["food-lakehouse", "databricks"],

) as dag :

    start = PythonOperator(
        task_id = "start_pipeline",
        python_callable = start_pipeline,
    )

    databricks = PythonOperator(
        task_id = "run_databricks_job",
        python_callable = run_databricks_job,
        execution_timeout=timedelta(minutes=60)
    )

    finish = PythonOperator(
        task_id = "finish_pipeline",
        python_callable = finish_pipeline,
    )

    start >> databricks >> finish