#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose cp spark-trainer/churn_counts.py spark-master:/tmp/churn_counts.py

docker compose exec -T spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --conf spark.driver.host=spark-master \
  --conf spark.driver.bindAddress=0.0.0.0 \
  --conf spark.cores.max=2 \
  --conf spark.executor.cores=1 \
  --executor-memory 512m \
  /tmp/churn_counts.py