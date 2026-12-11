"""PySpark + Delta Lake medallion transformations."""
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window


def create_spark(app_name: str = "enterprise-lakehouse-genai") -> SparkSession:
    return (SparkSession.builder.appName(app_name)
            .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
            .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
            .config("spark.sql.adaptive.enabled", "true")
            .config("spark.sql.shuffle.partitions", "8")
            .getOrCreate())


def read_bronze(spark: SparkSession, raw_path: str) -> DataFrame:
    return spark.read.json(raw_path)


def build_silver(bronze: DataFrame) -> DataFrame:
    """Normalize text, cast types, remove invalid records and deduplicate by business key."""
    cleaned = (bronze
        .withColumn("id", F.col("id").cast("long"))
        .withColumn("userId", F.col("userId").cast("long"))
        .withColumn("title", F.trim(F.col("title")))
        .withColumn("body", F.trim(F.col("body")))
        .withColumn("title", F.regexp_replace("title", r"\s+", " "))
        .withColumn("body", F.regexp_replace("body", r"\s+", " "))
        .withColumn("ingestion_date", F.to_date(F.col("_ingested_at"), "yyyyMMdd'T'HHmmss'Z'")))
    valid = cleaned.filter((F.col("id") > 0) & (F.col("userId") > 0) & F.length("title").isNotNull() & (F.length("title") > 0))
    window = Window.partitionBy("id").orderBy(F.col("_ingested_at").desc_nulls_last())
    return (valid.withColumn("_row_num", F.row_number().over(window))
            .filter(F.col("_row_num") == 1).drop("_row_num"))


def build_gold(silver: DataFrame) -> DataFrame:
    return (silver.groupBy("userId")
            .agg(F.countDistinct("id").alias("post_count"),
                 F.max(F.length("body")).alias("longest_post_chars"),
                 F.current_timestamp().alias("gold_updated_at")))


def write_delta(df: DataFrame, path: str, mode: str = "overwrite", partition_by: str | None = None) -> None:
    writer = df.write.format("delta").mode(mode).option("overwriteSchema", "true")
    if partition_by and partition_by in df.columns:
        writer = writer.partitionBy(partition_by)
    writer.save(path)
