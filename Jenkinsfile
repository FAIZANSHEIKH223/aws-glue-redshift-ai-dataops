pipeline {
  agent any
  options {
    timestamps()
    disableConcurrentBuilds()
    buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '10'))
    timeout(time: 120, unit: 'MINUTES')
  }
  environment {
    AWS_REGION = 'us-east-1'
    S3_BUCKET = 'faizan-glue-redshift-dataops'
    GLUE_JOB_NAME = 'dataops-etl-job'
    GLUE_CRAWLER_NAME = 'dataops-crawler'
    REDSHIFT_DATABASE = 'dataops_dw'
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Install dependencies') {
      steps { sh 'python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt' }
    }
    stage('Export MySQL to S3') {
      steps {
        withCredentials([
          usernamePassword(credentialsId: 'employee-mysql-credentials', usernameVariable: 'EMPLOYEE_DB_USER', passwordVariable: 'EMPLOYEE_DB_PASSWORD'),
          usernamePassword(credentialsId: 'files-mysql-credentials', usernameVariable: 'FILES_DB_USER', passwordVariable: 'FILES_DB_PASSWORD')
        ]) {
          sh '. .venv/bin/activate && python extraction/export_mysql_to_s3.py'
        }
      }
    }
    stage('Upload Glue script') {
      steps { sh 'aws s3 cp glue/etl_job.py s3://${S3_BUCKET}/scripts/glue/etl_job.py --region ${AWS_REGION}' }
    }
    stage('Run Glue ETL') {
      steps {
        sh '''
          RUN_ID=$(aws glue start-job-run --region ${AWS_REGION} --job-name ${GLUE_JOB_NAME} --arguments "{\"--BUCKET\":\"${S3_BUCKET}\"}" --query JobRunId --output text)
          while true; do
            STATE=$(aws glue get-job-run --region ${AWS_REGION} --job-name ${GLUE_JOB_NAME} --run-id ${RUN_ID} --query 'JobRun.JobRunState' --output text)
            echo "Glue state: ${STATE}"
            case "$STATE" in SUCCEEDED) break ;; FAILED|TIMEOUT|STOPPED|ERROR) exit 1 ;; *) sleep 20 ;; esac
          done
        '''
      }
    }
    stage('Run Glue crawler') {
      steps {
        sh '''
          aws glue start-crawler --region ${AWS_REGION} --name ${GLUE_CRAWLER_NAME} || true
          while true; do
            STATE=$(aws glue get-crawler --region ${AWS_REGION} --name ${GLUE_CRAWLER_NAME} --query 'Crawler.State' --output text)
            [ "$STATE" = "READY" ] && break
            sleep 15
          done
        '''
      }
    }
    stage('Load Redshift aggregates') {
      steps {
        withCredentials([
          string(credentialsId: 'redshift-workgroup', variable: 'REDSHIFT_WORKGROUP'),
          string(credentialsId: 'redshift-db-user', variable: 'REDSHIFT_DB_USER'),
          string(credentialsId: 'redshift-copy-role-arn', variable: 'REDSHIFT_COPY_IAM_ROLE_ARN')
        ]) {
          sh '. .venv/bin/activate && python redshift/load_aggregates.py'
        }
      }
    }
    stage('Generate Bedrock report') {
      steps {
        withCredentials([
          string(credentialsId: 'redshift-workgroup', variable: 'REDSHIFT_WORKGROUP'),
          string(credentialsId: 'redshift-db-user', variable: 'REDSHIFT_DB_USER'),
          string(credentialsId: 'bedrock-model-id', variable: 'BEDROCK_MODEL_ID')
        ]) {
          sh '. .venv/bin/activate && python ai/generate_insights.py'
        }
      }
    }
  }
  post {
    success { echo 'MySQL export, Glue ETL, Redshift load and AI report completed.' }
    failure { echo 'Pipeline failed. Inspect the failed stage and docs/troubleshooting.md.' }
    always { echo 'Pipeline execution finished.' }
  }
}
