# AWS setup guide

All resources use `us-east-1`.

## EC2 IAM role
Attach an EC2 instance profile. Jenkins AWS CLI/Boto3 calls use temporary role credentials; do not put access keys in Git or Jenkins. Scope permissions to this project's S3 bucket, Glue job/crawler actions, Redshift Data API actions, and `bedrock:InvokeModel` for the chosen model. Use `iam:PassRole` only when creating/updating the Glue job and only for the exact Glue role.

## S3
From the repository root on EC2:
```bash
export AWS_REGION=us-east-1
export S3_BUCKET=faizan-glue-redshift-dataops
bash scripts/bootstrap_s3.sh
```
S3 names are global. If the name is owned by another account, choose another globally unique name and update this repository consistently. Keep Block Public Access enabled.

## Glue
Create Glue database `dataops_database`.
Create a Glue service role with Glue/CloudWatch Logs permissions, S3 read access to `raw/`, and S3 write access to `processed/`, `redshift-load/` and `temporary/` in this bucket.
Create job `dataops-etl-job`; script path `s3://faizan-glue-redshift-dataops/scripts/glue/etl_job.py`; parameter `--BUCKET=faizan-glue-redshift-dataops`; temporary path `s3://faizan-glue-redshift-dataops/temporary/`. Start with the smallest supported worker setting.
Create crawler `dataops-crawler`, database `dataops_database`, target `s3://faizan-glue-redshift-dataops/processed/`, using the Glue role.

## Redshift Serverless
Create a Serverless namespace/workgroup in `us-east-1` with database `dataops_dw`. Keep it private if possible and configure budget alerts. Serverless is billable.
Run `redshift/01_create_schema.sql` and `redshift/02_create_tables.sql` against `dataops_dw`.
Associate a Redshift IAM role with the namespace/workgroup. It must trust Redshift and allow S3 ListBucket/GetObject for `s3://faizan-glue-redshift-dataops/redshift-load/*`. Store its ARN as Jenkins credential `redshift-copy-role-arn`.
Enable Redshift Data API use for the EC2 IAM role and create a DB user for the Data API.

## Bedrock
Enable a model available to your account in `us-east-1`. Store its exact model ID in Jenkins credential `bedrock-model-id`. Grant `bedrock:InvokeModel` for that model. Model availability varies by account.

## Cost
Glue, Redshift Serverless, S3 and Bedrock have usage charges. Set AWS Budgets alerts. Stop/delete Redshift Serverless resources when not practising if appropriate.
