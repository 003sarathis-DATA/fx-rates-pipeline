FROM apache/airflow:3.4.0

USER root
RUN apt-get update && apt-get install -y --no-install-recommends default-jre-headless ca-certificates-java \
    && printf '#!/bin/sh\ncommand -v "$@"\n' > /usr/local/bin/which \
    && chmod +x /usr/local/bin/which \
    && update-ca-certificates -f \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

USER airflow
RUN pip install --no-cache-dir pyspark==4.3.0 requests psycopg2-binary