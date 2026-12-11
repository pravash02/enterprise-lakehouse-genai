"""Run as a Databricks notebook source or import the functions in a notebook.

Set the paths for your Unity Catalog Volumes before running.
"""
from enterprise_platform.transformations.spark_pipeline import create_spark, read_bronze, build_silver, build_gold, write_delta

spark = create_spark()
BRONZE_PATH = "/Volumes/main/enterprise/bronze/posts"
SILVER_PATH = "/Volumes/main/enterprise/silver/posts"
GOLD_PATH = "/Volumes/main/enterprise/gold/user_post_metrics"

bronze_df = read_bronze(spark, BRONZE_PATH)
silver_df = build_silver(bronze_df)
gold_df = build_gold(silver_df)
write_delta(silver_df, SILVER_PATH)
write_delta(gold_df, GOLD_PATH)

print(f"Bronze rows: {bronze_df.count()}")
print(f"Silver rows: {silver_df.count()}")
print(f"Gold rows: {gold_df.count()}")
