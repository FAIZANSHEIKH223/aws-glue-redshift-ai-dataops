#!/usr/bin/env bash
set -euo pipefail
REGION="${AWS_REGION:-us-east-1}"
BUCKET="${S3_BUCKET:-faizan-glue-redshift-dataops}"
aws s3 cp glue/etl_job.py "s3://${BUCKET}/scripts/glue/etl_job.py" --region "$REGION"
