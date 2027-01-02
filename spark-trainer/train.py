# SmartChurn train.py - simple exam version
import sys
import json

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.ml.evaluation import BinaryClassificationEvaluator

# 1. Start Spark
spark = (SparkSession.builder
         .appName("SmartChurn")
         .getOrCreate())
spark.sparkContext.setLogLevel("WARN")

# 2. Read the CSV file
# sys.argv[1] = file path given in the docker run command
csv_path = sys.argv[1]
data = spark.read.csv(csv_path, header=True, inferSchema=True)
data.show(5)

# 3. Text columns -> numbers
# Example: "One year" -> 0, "Two year" -> 1
indexer = StringIndexer(
    inputCols=["contract_type", "payment_method"],
    outputCols=["contract_idx", "payment_idx"],
    handleInvalid="keep"
)

# 4. Numbers -> 0/1 columns
# So model does not think "Two year" is double of "One year"
encoder = OneHotEncoder(
    inputCols=["contract_idx", "payment_idx"],
    outputCols=["contract_vec", "payment_vec"]
)

# 5. Join all clue columns into one "features" column
# customer_id is NOT used. churned is the answer, not a clue.
assembler = VectorAssembler(
    inputCols=[
        "tenure_months",
        "monthly_charges",
        "total_charges",
        "support_tickets",
        "contract_vec",
        "payment_vec"
    ],
    outputCol="features"
)

# 6. Choose the model
model = RandomForestClassifier(
    featuresCol="features",
    labelCol="churned",
    seed=42
)

# Pipeline = chain of all steps
pipeline = Pipeline(stages=[indexer, encoder, assembler, model])

# 7. Split data: 80% learn, 20% test
train_data, test_data = data.randomSplit([0.8, 0.2], seed=42)

# Train the model
trained_model = pipeline.fit(train_data)

# Test the model
result = trained_model.transform(test_data)
result.select("customer_id", "churned", "prediction").show()

# Check marks of the model
accuracy = MulticlassClassificationEvaluator(
    labelCol="churned", metricName="accuracy"
).evaluate(result)

f1 = MulticlassClassificationEvaluator(
    labelCol="churned", metricName="f1"
).evaluate(result)

auc = BinaryClassificationEvaluator(
    labelCol="churned", metricName="areaUnderROC"
).evaluate(result)

print("Accuracy:", accuracy)
print("F1:", f1)
print("AUC:", auc)

# 8. Save model and its marks
trained_model.write().overwrite().save("/data/model")

marks = {"accuracy": accuracy, "f1": f1, "auc": auc, "rows": data.count()}
with open("/data/metadata.json", "w") as file:
    json.dump(marks, file)

print("Model saved")
spark.stop()
