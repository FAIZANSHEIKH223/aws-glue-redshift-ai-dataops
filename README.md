# aws-glue-redshift-ai-dataops

Third repository for the approved AWS Glue + Redshift + Bedrock learning project.

## Existing repositories (do not modify)
- `ec2-java-mysql-employee-app`: MySQL `employee_db`, table `employees`, user `employee_user`, app port 8080.
- `mysql-s3-ec2-project`: MySQL `file_storage`, table `files`, app port 5000. Its existing S3 bucket is not reused or modified.

## Approved names
- Region: `us-east-1`
- New bucket: `faizan-glue-redshift-dataops` (S3 names are globally unique; creation may require choosing another name)
- Glue database/crawler/job: `dataops_database` / `dataops-crawler` / `dataops-etl-job`
- Redshift database/schema: `dataops_dw` / `analytics`
- Jenkins job: `aws-glue-redshift-ai-dataops`

## Structure
```text
aws-glue-redshift-ai-dataops/
├── Jenkinsfile
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── config/project.json
├── extraction/export_mysql_to_s3.py
├── glue/etl_job.py
├── redshift/01_create_schema.sql
├── redshift/02_create_tables.sql
├── redshift/load_aggregates.py
├── ai/generate_insights.py
├── scripts/bootstrap_s3.sh
├── scripts/deploy_glue_job.sh
├── docs/aws_setup.md
├── docs/jenkins_setup.md
└── docs/troubleshooting.md
```

Jenkins exports both MySQL tables to this new bucket. AWS Glue transforms the exports and creates aggregate CSVs. Redshift loads only aggregate metrics. Bedrock receives aggregate metrics only, never employee names or email addresses. Glue does ETL; do not run Spark on the EC2 host.

Use `t2.large` or `t3.large` (both 2 vCPU / 8 GiB RAM) rather than `t3.small` for Jenkins + Java + Flask + MySQL on one host. Compare regional pricing before changing instance type. Existing repositories remain untouched.

Read `docs/aws_setup.md` and `docs/jenkins_setup.md` before running Jenkins. No AWS resource is created merely by adding this repository.
