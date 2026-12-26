import os,time,boto3
region=os.getenv("AWS_REGION","us-east-1")
bucket=os.environ["S3_BUCKET"]
workgroup=os.environ["REDSHIFT_WORKGROUP"]
database=os.getenv("REDSHIFT_DATABASE","dataops_dw")
dbuser=os.environ["REDSHIFT_DB_USER"]
role=os.environ["REDSHIFT_COPY_IAM_ROLE_ARN"]
api=boto3.client("redshift-data",region_name=region)

def run(sql):
    sid=api.execute_statement(WorkgroupName=workgroup,Database=database,DbUser=dbuser,Sql=sql)["Id"]
    while True:
        r=api.describe_statement(Id=sid); state=r["Status"]
        if state=="FINISHED": return
        if state in ("FAILED","ABORTED"): raise RuntimeError(r.get("Error","Redshift statement failed"))
        time.sleep(2)

def main():
    run("CREATE TABLE IF NOT EXISTS analytics.employee_department_summary_stage (department VARCHAR(255),employee_count BIGINT,average_salary DECIMAL(18,2),minimum_salary DECIMAL(18,2),maximum_salary DECIMAL(18,2),snapshot_date DATE)")
    run("CREATE TABLE IF NOT EXISTS analytics.file_export_summary_stage (source_database VARCHAR(128),source_table VARCHAR(128),record_count BIGINT,exported_at_utc VARCHAR(32),snapshot_date DATE)")
    run("TRUNCATE TABLE analytics.employee_department_summary_stage")
    run("TRUNCATE TABLE analytics.file_export_summary_stage")
    run(f"COPY analytics.employee_department_summary_stage FROM 's3://{bucket}/redshift-load/employee_department_summary/' IAM_ROLE '{role}' FORMAT AS CSV IGNOREHEADER 1 REGION '{region}'")
    run(f"COPY analytics.file_export_summary_stage FROM 's3://{bucket}/redshift-load/file_export_summary/' IAM_ROLE '{role}' FORMAT AS CSV IGNOREHEADER 1 REGION '{region}'")
    run("DELETE FROM analytics.employee_department_summary")
    run("INSERT INTO analytics.employee_department_summary SELECT * FROM analytics.employee_department_summary_stage")
    run("DELETE FROM analytics.file_export_summary")
    run("INSERT INTO analytics.file_export_summary SELECT * FROM analytics.file_export_summary_stage")
    print("Aggregate metrics loaded into Redshift.")

if __name__=="__main__": main()
