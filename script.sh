
aws --debug s3 cp /Users/younesslasmak/Documents/work/poc001/job.py s3://poc001-data-bucket-job/scripts/job.py \
  --profile lab

# Start the Glue job and print the JobRunId
JOB_RUN_ID=$(aws --debug glue start-job-run \
  --job-name example-vpc-job \
  --profile lab \
  --query 'JobRunId' --output text 2> debug.log)

echo "Started Glue job run: ${JOB_RUN_ID}" > debug.log