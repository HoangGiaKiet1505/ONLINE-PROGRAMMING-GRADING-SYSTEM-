# Online Judge – Week 2 Worker (Revised)

This revision aligns the SQS message with the illustrative fields in the approved Week 2 plan while retaining an explicit safe-demo job type.

## Safety boundary
- Supports only `healthcheck` and `safe_demo`.
- Does not download, compile, execute, or evaluate user-submitted source code.
- `sourceObjectKey` is metadata only in this prototype.
- Do not enable untrusted-code execution until a separate sandbox has been designed and validated.

## SQS message contract
See `schemas/sqs-message.json` and `docs/worker-design.md`.

The message uses the plan's camelCase names:
`submissionId`, `problemId`, `language`, `sourceObjectKey`, `submittedAt`.
It adds `schemaVersion`, `jobType`, and optional `demoValues` for validation and safe demonstration.

## DynamoDB
Table name is supplied through `DDB_TABLE`.
Partition key must be `submission_id` (String). The Worker maps message `submissionId` to DynamoDB key `submission_id`.

## Local test (PowerShell)
```powershell
docker build -t oj-grading-worker:week2 .
docker run --rm -e MOCK_MODE=true oj-grading-worker:week2
```

Expected log contains `MOCK_JOB_COMPLETED`.

## AWS mode
Set `MOCK_MODE=false`, `AWS_REGION`, `SQS_QUEUE_URL`, and `DDB_TABLE`.
Use the ECS task role provided by the lab, if it has the required SQS and DynamoDB permissions. Never put AWS keys in the image or source code.
