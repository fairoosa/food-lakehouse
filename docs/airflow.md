# Airflow Integration

## Overview

I integrated Apache Airflow with my Food Lakehouse project to automate and manage the Databricks data pipeline.

Earlier, I was running the Databricks notebooks manually. Now, Airflow can trigger the complete Databricks Job, monitor its execution, and identify whether it finished successfully or failed.

I used Apache Airflow 3.4.1 with Docker to run Airflow locally on my Windows machine.

## How the Pipeline Works

I created a DAG named `food_lakehouse_pipeline`.

The DAG has three tasks:

1. **start_pipeline:** Marks the beginning of the pipeline.
2. **run_databricks_job:** Starts the Databricks Job using the Databricks REST API and monitors its status.
3. **finish_pipeline:** Runs after the Databricks Job completes successfully.

The tasks execute in this order:

`start_pipeline → run_databricks_job → finish_pipeline`

Inside Databricks, the Job contains four tasks:

- Bronze – Loads the raw data.
- Silver – Cleans and transforms the data.
- Gold – Creates the final analytical tables.
- Quality Checks – Validates the processed data.

These tasks run in sequence based on their dependencies.

## Connecting Airflow with Databricks

I used Python's `requests` library to communicate with the Databricks REST API.

First, Airflow sends a POST request to the `jobs/run-now` endpoint to start the Databricks Job.

Databricks returns a Run ID, which I use to track that particular execution.

After starting the Job, Airflow sends GET requests to the `jobs/runs/get` endpoint every 30 seconds to check its status.

- If the Job is still running, Airflow continues checking.
- If the Job succeeds, the Python task completes successfully.
- If the Job fails, the Python function raises an exception.

I also added a 55-minute timeout so that the monitoring process does not continue indefinitely.

## Retries and Error Handling

I configured the DAG with two retries and a two-minute delay between attempts.

During testing, the first two attempts failed because of an indentation mistake in my Python code.

I had accidentally placed the `raise TimeoutError` statement inside the `while` loop. Because of this, the task stopped after the first 30-second polling interval instead of waiting for the configured timeout.

I corrected the indentation by moving the timeout exception outside the loop.

After fixing the issue, the third attempt successfully started and monitored the Databricks Job until completion.

This helped me understand how Airflow handles task failures and retries.

One thing I also learned is that when Airflow retries a task, it can start another Databricks Job run. The previous Databricks run may continue independently, so duplicate job execution needs to be considered in production pipelines.

## Managing Credentials

I stored the Databricks workspace URL, access token, and Job ID in an `.env` file.

I passed these values to the Airflow containers through Docker Compose environment variables.

I added `.env` and Airflow log folders to `.gitignore` to avoid pushing secrets and generated logs to GitHub.

## Schedule

I configured the DAG with a daily schedule (`@daily`) and disabled catchup.

For development and testing, I also triggered DAG runs manually through the Airflow UI.

## Final Result

The integration is working successfully.

Airflow starts the Databricks Job, monitors its execution through the REST API, and waits for the final status.

The latest successful run completed all four Databricks tasks:

- Bronze – Success
- Silver – Success
- Gold – Success
- Quality Checks – Success

After Databricks returned a successful status, the Airflow task also completed successfully, and the downstream `finish_pipeline` task ran.

## What I Learned

Through this integration, I learned:

- How to create and manage an Airflow DAG.
- How task dependencies work.
- How PythonOperator executes a Python function.
- How to connect Airflow with an external service using a REST API.
- How to monitor a long-running Databricks Job.
- How to handle timeouts, exceptions, and retries.
- How Docker Compose manages the Airflow environment.
- How to keep credentials outside the Git repository.

**One important concept I learned:** Airflow is responsible for orchestration, while Databricks handles the actual data processing.