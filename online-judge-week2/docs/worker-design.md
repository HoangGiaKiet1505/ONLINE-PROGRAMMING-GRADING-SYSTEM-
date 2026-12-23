# Worker design – Week 2

## Flow
Backend API -> SQS Standard Queue -> ECS Worker -> DynamoDB status update -> CloudWatch Logs.

## SQS message
The initial field names from `week2-plan.md` are retained:
- `submissionId`
- `problemId`
- `language`
- `sourceObjectKey`
- `submittedAt`

The implementation adds `jobType` to distinguish safe prototype jobs (`healthcheck` and `safe_demo`). `demoValues` is optional and used only by the fixed arithmetic demo.

## DynamoDB mapping
The DynamoDB table partition key is `submission_id` (String). The Worker maps message field `submissionId` to the table key `submission_id`.

The Backend must create the submission item before the Worker updates it.

## Security boundary
This prototype does not fetch or execute `sourceObjectKey`. It never compiles or runs submitted code. A separate sandbox with verified network, credential, CPU, memory, time, process and filesystem isolation is required before untrusted execution is enabled.
