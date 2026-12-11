"""Illustrative Delta MERGE for CDC/upsert workloads on Databricks."""
from delta.tables import DeltaTable
from pyspark.sql import functions as F

TARGET = "main.enterprise.silver_customer"
SOURCE = "main.enterprise.bronze_customer_changes"

target = DeltaTable.forName(spark, TARGET)
source = spark.table(SOURCE).withColumn("_processed_at", F.current_timestamp())
(target.alias("t").merge(source.alias("s"), "t.customer_id = s.customer_id")
 .whenMatchedUpdateAll(condition="s.change_timestamp >= t.change_timestamp")
 .whenNotMatchedInsertAll()
 .execute())
