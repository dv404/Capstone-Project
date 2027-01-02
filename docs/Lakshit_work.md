
# Lakshit's Work — PySpark Setup & Data Exploration

This log documents setting up and verifying **PySpark** locally against `sample-data/customers.csv` for the **SmartChurn AI** capstone project.

---

## 1. Environment Check, Launch PySpark Shell & Define Schema

![PySpark Setup and Schema Definition](images/lakshit_01_spark_setup.jpg)

### Code

```bash
python -c "import pyspark; print(pyspark.__version__)"
java -version
SPARK_LOCAL_IP=127.0.0.1 pyspark --master 'local[2]'
```

```python
schema = """
    customer_id STRING,
    tenure_months INT,
    monthly_charges DOUBLE,
    total_charges DOUBLE,
    support_tickets INT,
    contract_type STRING,
    payment_method STRING,
    churned INT
"""
```

### What It Does

- Verifies that **PySpark (`4.3.0`)** and **Java (OpenJDK `21.0.9`)** are installed and ready.
- Starts an interactive PySpark shell in local mode with **2 worker threads** (`local[2]`), binding locally via `SPARK_LOCAL_IP=127.0.0.1` and exposing the Spark Web UI at `http://localhost:4040`.
- Defines an explicit DDL schema matching the `customers.csv` specification so types are enforced consistently instead of relying on schema inference.

---

## 2. Load & Inspect `sample-data/customers.csv`

![Loading CSV and Inspecting Data](images/lakshit_02_load_csv.jpg)

### Code

```python
customers = spark.read.csv(
    "sample-data/customers.csv",
    header=True,
    schema=schema,
    enforceSchema=False,
    mode="FAILFAST"
)

customers.printSchema()
customers.show(5, truncate=False)
customers.count()
```

### What It Does

- Reads `sample-data/customers.csv` into a Spark DataFrame using the header row and the explicit `schema`.
- `mode="FAILFAST"` immediately throws an error if any malformed row is encountered during parsing.
- `printSchema()` confirms all 8 column names and data types (`string`, `integer`, `double`).
- `show(5, truncate=False)` previews the first 5 customer records without truncating column values.
- `count()` verifies the total number of rows loaded (**24 rows**).

---

## 3. Churn Aggregation & Partition Check

![Churn Summary and Repartitioning](images/lakshit_03_agg_partitions.jpg)

### Code

```python
from pyspark.sql import functions as F

summary = customers.groupBy("contract_type").agg(
    F.count("*").alias("customers"),
    F.sum("churned").alias("churned")
)

summary.orderBy("contract_type").show()

print(spark.sparkContext.master)
print(customers.rdd.getNumPartitions())

customers.repartition(4).groupBy(F.spark_partition_id()).count().show()
```

### What It Does

- Groups customers by `contract_type` and computes total customers and total churned per contract type:
  - **Month-to-month:** 11 customers, 10 churned
  - **One year:** 6 customers, 2 churned
  - **Two year:** 7 customers, 0 churned
- Checks the active Spark master (`local[2]`) and the DataFrame's default partition count (`1`).
- Repartitions the DataFrame into **4 partitions** and verifies with `F.spark_partition_id()` that the 24 rows are evenly distributed (**6 rows per partition**).

---

## 4. Docker Compose Spark Cluster & Shell Commands

Shell commands used after starting up `docker-compose.yml` to launch the Spark cluster and connect to it with PySpark.

![Docker Compose Spark Cluster](images/lakshit_04_docker_spark.jpg)

### Code

```bash
docker compose up -d
docker compose ps
docker compose exec spark-master /opt/spark/bin/pyspark \
  --master spark://spark-master:7077 \
  --conf spark.driver.host=spark-master \
  --conf spark.driver.bindAddress=0.0.0.0 \
  --conf spark.cores.max=2 \
  --conf spark.executor.cores=1 \
  --executor-memory 512m
```

```python
print(spark.sparkContext.master)
# Output: spark://spark-master:7077
```

### What It Does

- `docker compose up -d` pulls `apache/spark:4.0.1-python3` and starts `spark-master`, `spark-worker-1`, and `spark-worker-2` in detached mode.
- `docker compose ps` verifies all 3 containers are running and checks the exposed master ports (`4045->4040` for the app UI and `8085->8080` for the Spark Master UI).
- `docker compose exec spark-master /opt/spark/bin/pyspark ...` opens a PySpark shell connected to the standalone Spark cluster (`spark://spark-master:7077`) with 2 max cores, 1 core per executor, and `512m` executor memory.
- `print(spark.sparkContext.master)` confirms the session is attached to the Docker Spark cluster (`spark://spark-master:7077`) instead of local mode.

---

## 5. `spark-trainer/` Scripts & Parallel Spark Cluster (`docker-compose.yml`)

Moved the PySpark exploration code into `spark-trainer/churn_counts.py`, added `spark-trainer/run-churn.sh` *(written by AI)* to submit jobs to the cluster, and updated `docker-compose.yml` to model a multi-node system where PySpark runs parallel processing across a master and two workers.

### `spark-trainer/churn_counts.py`
- **`SCHEMA`**: Explicitly defines the 8 columns and data types matching `sample-data/customers.csv` (`customer_id`, `tenure_months`, `monthly_charges`, `total_charges`, `support_tickets`, `contract_type`, `payment_method`, `churned`).
- **`SparkSession.builder.appName("Capston-Project").getOrCreate()`**: Initializes the Spark session (works both locally and when submitted to the Docker cluster).
- **`spark.sparkContext.setLogLevel("ERROR")`**: Suppresses noisy INFO/WARN logs so output stays clean.
- **`try / finally: spark.stop()`**: Ensures the Spark session is always cleanly stopped even if an error occurs.
- **`spark.read.csv("/data/customers.csv", ...)`**: Reads `/data/customers.csv` (mounted read-only from `./sample-data` via `docker-compose.yml`) with `header=True`, `schema=SCHEMA`, `enforceSchema=False`, and `mode="FAILFAST"`.
- **`printSchema()` & `show(5, truncate=False)`**: Prints the column schema and previews the first 5 rows.
- **`repartition(4).groupBy("contract_type").agg(...)`**: Splits the data into 4 partitions for parallel processing, then counts total customers and sums `churned` per `contract_type`.
- **`orderBy("contract_type").show(truncate=False)`**: Displays the churn summary sorted alphabetically by contract type.

### `spark-trainer/run-churn.sh` *(written by AI)*
- Moves to the repo root with `cd "$(dirname "$0")/.."`.
- Copies `spark-trainer/churn_counts.py` into the `spark-master` container at `/tmp/churn_counts.py`.
- Runs `spark-submit` against `spark://spark-master:7077` with `spark.cores.max=2`, `spark.executor.cores=1`, and `512m` executor memory.

### `docker-compose.yml`
- Uses a shared anchor (`x-spark-common`) with `apache/spark:4.0.1-python3` and mounts `./sample-data:/data:ro` into all nodes.
- Starts 3 containers resembling a real distributed Spark cluster:
  - **`spark-master`**: Exposes Master UI on `127.0.0.1:8085->8080` and App UI on `127.0.0.1:4045->4040`.
  - **`spark-worker-1`** & **`spark-worker-2`**: Each registers with `spark://spark-master:7077` using `1` core and `1g` memory for parallel task execution.

### Output

![Churn Counts Output](images/lakshit_05_run_churn_output.jpg)

```text
+--------------+---------+-------+
|contract_type |customers|churned|
+--------------+---------+-------+
|Month-to-month|11       |10     |
|One year      |6        |2      |
|Two year      |7        |0      |
+--------------+---------+-------+
```

---

**In a nutshell:** Set up PySpark locally and in a multi-node Docker Compose cluster (`spark-master` + 2 workers), validated `customers.csv` with an explicit schema, and ran a parallelized churn aggregation job via `spark-trainer/churn_counts.py` and `spark-trainer/run-churn.sh`.
