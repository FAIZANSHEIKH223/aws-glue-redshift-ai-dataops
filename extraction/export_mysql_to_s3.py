import csv, json, os
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
import boto3, pymysql
from dotenv import load_dotenv

load_dotenv()
REGION=os.getenv("AWS_REGION","us-east-1")
BUCKET=os.environ["S3_BUCKET"]
HOST=os.getenv("MYSQL_HOST","127.0.0.1")
PORT=int(os.getenv("MYSQL_PORT","3306"))
RUN=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
WORK=Path("exports")/RUN
S3=boto3.client("s3",region_name=REGION)

def convert(v):
    if isinstance(v,(datetime,date)): return v.isoformat()
    if isinstance(v,Decimal): return str(v)
    if isinstance(v,bytes): return v.decode("utf-8",errors="replace")
    return v

def connect(db,user,password):
    return pymysql.connect(host=HOST,port=PORT,user=user,password=password,database=db,
        charset="utf8mb4",cursorclass=pymysql.cursors.DictCursor,connect_timeout=15)

def upload(path,key):
    S3.upload_file(str(path),BUCKET,key)
    print(f"Uploaded s3://{BUCKET}/{key}")

def main():
    # Employee source schema is defined by the existing Java project.
    conn=connect(os.getenv("EMPLOYEE_DB","employee_db"),os.environ["EMPLOYEE_DB_USER"],os.environ["EMPLOYEE_DB_PASSWORD"])
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM employees")
            employees=cur.fetchall()
    finally: conn.close()
    if not employees: raise RuntimeError("employee_db.employees is empty; refusing to publish empty snapshot")
    required={"id","name","email","department","salary"}
    if not required.issubset(employees[0]): raise RuntimeError(f"Employee table must contain {sorted(required)}")
    WORK.mkdir(parents=True,exist_ok=True)
    ep=WORK/"employees.csv"
    with ep.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(employees[0])); w.writeheader()
        for row in employees: w.writerow({k:convert(v) for k,v in row.items()})
    upload(ep,f"raw/employees/run_id={RUN}/employees.csv")

    # Export the Flask table dynamically; no column names are assumed.
    fdb=os.getenv("FILES_DB","file_storage"); ftable=os.getenv("FILES_TABLE","files")
    conn=connect(fdb,os.environ["FILES_DB_USER"],os.environ["FILES_DB_PASSWORD"])
    try:
        with conn.cursor() as cur:
            cur.execute(f"SELECT * FROM `{ftable}`"); records=cur.fetchall()
            cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s ORDER BY ORDINAL_POSITION",(fdb,ftable))
            columns=[r["COLUMN_NAME"] for r in cur.fetchall()]
    finally: conn.close()
    fp=WORK/"files.jsonl"
    with fp.open("w",encoding="utf-8") as f:
        for row in records:
            f.write(json.dumps({"source_database":fdb,"source_table":ftable,"record":{k:convert(v) for k,v in row.items()}},default=str)+"\n")
    sp=WORK/"files_summary.json"
    sp.write_text(json.dumps({"source_database":fdb,"source_table":ftable,"record_count":len(records),"column_names":columns,"exported_at_utc":RUN},indent=2))
    upload(fp,f"raw/files/run_id={RUN}/files.jsonl")
    upload(sp,f"raw/files-summary/run_id={RUN}/files_summary.json")
    print(f"Export done: employees={len(employees)}, file records={len(records)}")

if __name__=="__main__": main()
