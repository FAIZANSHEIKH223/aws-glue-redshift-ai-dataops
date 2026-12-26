# Jenkins setup

Create these credentials in Manage Jenkins > Credentials:

| ID | Type | Value |
|---|---|---|
| `employee-mysql-credentials` | Username with password | `employee_user` and its real MySQL password |
| `files-mysql-credentials` | Username with password | Actual username configured by the existing Flask app and its password |
| `redshift-workgroup` | Secret text | Redshift Serverless workgroup name |
| `redshift-db-user` | Secret text | Redshift database username |
| `redshift-copy-role-arn` | Secret text | Redshift-associated IAM role ARN with S3 read access |
| `bedrock-model-id` | Secret text | Exact Bedrock model ID enabled in your account |

Do not guess the Flask MySQL username: use the actual value from the existing app configuration. Do not put passwords or AWS keys in this repository.

Create a Pipeline job named `aws-glue-redshift-ai-dataops`, choose Pipeline script from SCM > Git, enter this repository URL and branch (`main`), then save. Run manually first.

The EC2 Jenkins host needs Python 3, `python3-venv`, pip, AWS CLI v2 and access to MySQL at `127.0.0.1:3306`. AWS calls should use the EC2 instance profile.
