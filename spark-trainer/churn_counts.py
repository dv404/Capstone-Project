from pyspark.sql import SparkSession, functions as F

SCHEMA = """
    customer_id STRING,
    tenure_months INT,
    monthly_charges DOUBLE,
    total_charges DOUBLE,
    support_tickets INT,
    contract_type STRING,
    payment_method STRING,
    churned INT
"""

def main():
    spark = (
        SparkSession
        .builder
        .appName("Capston-Project")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    # Using try/ finally because had some errors couldnt figure out
    try:
        customers = spark.read.csv(
            "/data/customers.csv",
            header=True,
            schema=SCHEMA,
            enforceSchema=False,
            mode="FAILFAST"
        )

        # Print the schema and show the first 5 rows
        customers.printSchema()
        customers.show(5, truncate=False)

        # Repartitioning the data into 4 parts for parallel processing
        summary = customers.repartition(4).groupBy("contract_type").agg(
            F.count("*").alias("customers"),
            F.sum("churned").alias("churned"),
        )

        summary.orderBy("contract_type").show(truncate=False)
        
    finally:
        spark.stop()


if __name__ == "__main__":
    main()