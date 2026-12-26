# Troubleshooting

- MySQL access denied: verify Jenkins credentials against the deployed MySQL accounts. For Flask, use its real configured DB username, not an assumed value.
- MySQL connection refused: ensure MySQL listens on localhost port 3306. Do not expose it publicly.
- AWS credentials unavailable: attach an EC2 instance profile; never hardcode keys.
- S3 bucket unavailable: names are globally unique; select a replacement and update config/Jenkinsfile consistently.
- Glue job/crawler not found: create `dataops-etl-job` and `dataops-crawler` as documented.
- Glue permission errors: check the Glue role's S3 and CloudWatch Logs access.
- Redshift COPY fails: verify the Redshift role trust, S3 GetObject/ListBucket, file paths, region and table columns.
- Redshift Data API fails: verify workgroup, database, DB user and EC2 IAM permissions.
- Bedrock access denied: enable a model in `us-east-1` and grant InvokeModel.
- EC2 memory pressure: do not run Spark locally; Glue does ETL. `t2.large`/`t3.large` (8 GiB) is more suitable than `t3.small` for this combined host.
