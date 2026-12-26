import json,os,time
from datetime import datetime,timezone
import boto3
region=os.getenv("AWS_REGION","us-east-1"); bucket=os.environ["S3_BUCKET"]
api=boto3.client("redshift-data",region_name=region)
bedrock=boto3.client("bedrock-runtime",region_name=region)
s3=boto3.client("s3",region_name=region)

def query(sql):
    sid=api.execute_statement(WorkgroupName=os.environ["REDSHIFT_WORKGROUP"],
        Database=os.getenv("REDSHIFT_DATABASE","dataops_dw"),DbUser=os.environ["REDSHIFT_DB_USER"],Sql=sql)["Id"]
    while True:
        r=api.describe_statement(Id=sid)
        if r["Status"]=="FINISHED": break
        if r["Status"] in ("FAILED","ABORTED"): raise RuntimeError(r.get("Error","Query failed"))
        time.sleep(2)
    return api.get_statement_result(Id=sid).get("Records",[])

def main():
    # Only aggregate metrics are sent to the model; no names or email addresses.
    data={
      "department_aggregates":query("SELECT department,employee_count,average_salary FROM analytics.employee_department_summary ORDER BY employee_count DESC LIMIT 20"),
      "file_export_counts":query("SELECT source_database,source_table,record_count,exported_at_utc FROM analytics.file_export_summary ORDER BY snapshot_date DESC LIMIT 10")
    }
    prompt=("Summarize these aggregate metrics. Explain trends, data-quality questions and useful next analyses. Do not identify individuals or invent facts. Data: "+json.dumps(data,default=str))
    response=bedrock.converse(modelId=os.environ["BEDROCK_MODEL_ID"],
      messages=[{"role":"user","content":[{"text":prompt}]}],
      inferenceConfig={"maxTokens":700,"temperature":0.2})
    report=response["output"]["message"]["content"][0]["text"]
    key="ai-reports/"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+".txt"
    s3.put_object(Bucket=bucket,Key=key,Body=report.encode(),ContentType="text/plain",ServerSideEncryption="AES256")
    print("AI report saved to s3://"+bucket+"/"+key)

if __name__=="__main__": main()
