"""Retail customer Medallion pipeline for Databricks + Unity Catalog.

Run after installing/including the enterprise_platform package in the workspace.
The source DataFrame below is a small demonstration; replace it with the approved
source ingestion DataFrame when wiring the REST/Auto Loader ingestion stage.
"""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window

CATALOG = "enterprise_lakehouse_dev"
BRONZE_TABLE = f"{CATALOG}.retail_bronze.customers"
SILVER_TABLE = f"{CATALOG}.retail_silver.customers"
QUARANTINE_TABLE = f"{CATALOG}.retail_silver.customers_quarantine"
GOLD_TABLE = f"{CATALOG}.retail_gold.customer_summary"


def split_valid_and_quarantine(source: DataFrame) -> tuple[DataFrame, DataFrame]:
    """Normalize customer fields and attach explicit rejection reasons."""
    normalized = (
        source.withColumn("name", F.trim(F.col("name")))
        .withColumn("country", F.upper(F.trim(F.col("country"))))
    )
    reason = F.concat_ws(
        ", ",
        F.when(F.col("customer_id").isNull(), F.lit("Missing customer_id")),
        F.when(F.col("name").isNull() | (F.col("name") == ""), F.lit("Missing customer name")),
        F.when(F.col("country").isNull() | (F.col("country") == ""), F.lit("Missing country")),
        F.when(F.col("salary").isNull() | (F.col("salary") <= 0), F.lit("Invalid salary")),
    )
    assessed = normalized.withColumn("rejection_reason", reason)
    valid = assessed.filter(F.col("rejection_reason") == "").drop("rejection_reason")
    quarantine = assessed.filter(F.col("rejection_reason") != "")
    return valid, quarantine


def deduplicate_latest(valid: DataFrame) -> DataFrame:
    """Keep the latest ingested row per customer; ties need a source sequence in production."""
    window = Window.partitionBy("customer_id").orderBy(F.col("ingestion_timestamp").desc_nulls_last())
    return (
        valid.withColumn("_row_num", F.row_number().over(window))
        .filter(F.col("_row_num") == 1)
        .drop("_row_num")
    )


def build_gold(silver: DataFrame) -> DataFrame:
    return silver.groupBy("country").agg(
        F.countDistinct("customer_id").alias("total_customers"),
        F.round(F.avg("salary"), 2).alias("average_salary"),
        F.max("salary").alias("maximum_salary"),
        F.min("salary").alias("minimum_salary"),
    )


def run(source: DataFrame) -> None:
    """Persist the Bronze, Silver, quarantine and Gold Delta tables."""
    (source.write.format("delta").mode("append").saveAsTable(BRONZE_TABLE))
    valid, quarantine = split_valid_and_quarantine(source)
    silver = deduplicate_latest(valid)
    (silver.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(SILVER_TABLE))
    (quarantine.write.format("delta").mode("append").saveAsTable(QUARANTINE_TABLE))
    gold = build_gold(silver)
    (gold.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(GOLD_TABLE))


# In a Databricks notebook/job, `spark` is provided by the runtime.
# Replace this example source with the project's ingestion output.
if __name__ == "__main__":
    raise RuntimeError("Create the source DataFrame in your Databricks job and call run(source_df).")
