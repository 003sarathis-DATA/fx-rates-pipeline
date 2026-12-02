# FX Rates Pipeline

An automated daily data pipeline: it fetches USD exchange rates, calculates weekly averages with PySpark, stores them in PostgreSQL, and checks the result. Everything runs in Docker and is scheduled by Airflow.

## Flow

```mermaid
flowchart LR
    API[Frankfurter API] --> F[fetch: save raw JSON]
    F --> L[load: PySpark weekly average]
    L --> DB[(PostgreSQL: weekly_rates)]
    DB --> C[check: data quality]
    S[Airflow daily schedule] -.starts.-> F
```

## What each part does

| Task | File | What it does |
|---|---|---|
| fetch | `scripts/fetch_rates.py` | Calls the API for the last 14 days of USD to INR and EUR rates and saves the untouched response as `raw_rates.json` |
| load | `scripts/weekly_job.py` | Flattens the JSON, calculates the average rate per week and currency with PySpark, writes the result to PostgreSQL |
| check | `scripts/check_rates.py` | Fails the run if the table is empty, has missing or non-positive rates, or has duplicate rows |
| DAG | `airflow/dags/rates_dag.py` | Runs fetch, then load, then check, every day, with 2 retries per task |

## Design decisions

- **Raw data is kept** as a JSON file, so results can be recalculated if the logic changes.
- **The load is idempotent**: the table is truncated and rewritten on each run, and it has a primary key on `(week_start, currency)`, so re-running never creates duplicates.
- **A data-quality task** runs after the load, so a green run means the data is also valid.
- **Retries** (2 more tries, 2 minutes apart) handle small network failures.

## Tech

Python, PySpark, PostgreSQL, Apache Airflow, Docker.

## How to run

1. Create a network and the database:

```
docker network create pipeline-net
docker run --name rates-db --network pipeline-net -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=rates -p 5432:5432 -d postgres:16
docker exec -it rates-db psql -U postgres -d rates -c "CREATE TABLE weekly_rates (week_start DATE, currency TEXT, avg_rate NUMERIC(12,4), days INT, PRIMARY KEY (week_start, currency));"
```

2. Build the Airflow image (it includes Java and PySpark):

```
docker build -t my-airflow airflow
```

3. Start Airflow, mounting `scripts` as `/work` and `airflow/dags` as the DAGs folder (use the full path of this project folder):

```
docker run -d --name airflow --network pipeline-net -p 8080:8080 -v <project-path>/scripts:/work -v <project-path>/airflow/dags:/opt/airflow/dags my-airflow standalone
```

4. Get the generated admin password with `docker logs airflow`, open http://localhost:8080, and trigger the `daily_rates_pipeline` DAG.

5. Check the result:

```
docker exec -it rates-db psql -U postgres -d rates -c "SELECT * FROM weekly_rates ORDER BY week_start, currency;"
```

## Limitations

- Airflow runs in `standalone` mode, which is for learning and not production.
- Database credentials are plain defaults for local use. A real deployment would use secrets.
- The pipeline keeps a rolling 14-day window, not the full history.