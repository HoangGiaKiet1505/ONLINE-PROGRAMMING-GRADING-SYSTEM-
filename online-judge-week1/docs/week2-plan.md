# 5. Week 2 Implementation Plan

## Objectives

Implement the first working path from submission intake to asynchronous worker processing.

## Tasks

1. Finalize backend API contract for creating and retrieving submissions.
2. Define the SQS message schema and queue retry/visibility-timeout behavior.
3. Create the ECR repository and build a minimal worker container image.
4. Create the ECS cluster and deploy a worker using the permitted launch type.
5. Create the DynamoDB table and define the submission item schema.
6. Create/configure the S3 bucket if source or test files are stored there.
7. Implement a basic worker that consumes a queue message and writes a processing status.
8. Add CloudWatch logging and capture deployment evidence.
9. Test one harmless sample job before enabling any untrusted-code execution.

## Initial SQS message example

```json
{
  "submissionId": "sub-example-001",
  "problemId": "problem-example-001",
  "language": "python",
  "sourceObjectKey": "submissions/sub-example-001/source.py",
  "submittedAt": "2026-12-20T00:00:00Z"
}
```

This is an illustrative schema. Final fields and validation rules must match the implemented backend.

## Definition of done

- A test submission creates a record.
- A queue message is delivered to the worker.
- The worker processes the message and updates the record.
- Logs are available for troubleshooting.
- No untrusted source is executed until sandbox isolation has been validated.
