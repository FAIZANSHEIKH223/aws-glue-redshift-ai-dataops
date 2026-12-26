import sys
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import functions as F

args=getResolvedOptions(sys.argv,["JOB_NAME","BUCKET"])
sc=SparkContext()
ctx=GlueContext(sc)
spark=ctx.spark_session
job=Job(ctx); job.init(args["JOB_NAME"],args)
b=args["BUCKET"]

emp=spark.read.option("header","true").option("inferSchema","true").csv(f"s3://{b}/raw/employees/")
required={"id","name","email","department","salary"}
missing=required-set(emp.columns)
if missing: raise ValueError(f"Missing employee fields: {sorted(missing)}")
emp=(emp.withColumn("id",F.col("id").cast("long"))
    .withColumn("department",F.trim(F.coalesce(F.col("department").cast("string"),F.lit("Unknown"))))
    .withColumn("salary",F.col("salary").cast("decimal(18,2)"))
    .filter(F.col("id").isNotNull()).dropDuplicates(["id"]))
emp.write.mode("overwrite").format("parquet").option("compression","snappy").save(f"s3://{b}/processed/employees/")

summary=(emp.groupBy("department").agg(
    F.countDistinct("id").alias("employee_count"),
    F.round(F.avg("salary"),2).alias("average_salary"),
    F.min("salary").alias("minimum_salary"),
    F.max("salary").alias("maximum_salary"))
    .withColumn("snapshot_date",F.current_date()))
summary.coalesce(1).write.mode("overwrite").option("header","true").csv(f"s3://{b}/redshift-load/employee_department_summary/")

files=spark.read.json(f"s3://{b}/raw/files/")
if files.columns:
    files.write.mode("overwrite").format("parquet").option("compression","snappy").save(f"s3://{b}/processed/files/")

fs=spark.read.option("multiLine","true").json(f"s3://{b}/raw/files-summary/")
fs.select(F.col("source_database").cast("string"),F.col("source_table").cast("string"),
    F.col("record_count").cast("long"),F.col("exported_at_utc").cast("string")
).withColumn("snapshot_date",F.current_date()).coalesce(1).write.mode("overwrite").option("header","true").csv(
    f"s3://{b}/redshift-load/file_export_summary/")
print("Glue ETL complete. Department aggregates:",summary.count())
job.commit()
