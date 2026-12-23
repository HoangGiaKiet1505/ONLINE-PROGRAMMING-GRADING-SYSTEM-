# Online Programming Grading System – Week 2

## 1. Project Overview

This project is a prototype of an Online Programming Grading System developed as part of the Week 2 implementation.

The system demonstrates how a backend receives programming submissions, stores source code, sends processing requests to a queue, and receives processing results from a worker running on AWS.

**Important:** This is currently a safe processing prototype, not a complete online judge. It does not execute or evaluate user-submitted source code.

## 2. System Architecture

The current prototype uses the following components:

- **Flask Backend:** Provides REST APIs for submitting and retrieving submissions.
- **Amazon S3:** Stores submitted source code.
- **Amazon SQS:** Delivers submission messages to the worker.
- **Amazon ECS Fargate:** Runs the grading worker.
- **Amazon DynamoDB:** Stores submission status and processing results.
- **Amazon ECR:** Stores the Docker image of the worker.
- **Amazon CloudWatch:** Collects worker logs.

### Processing Flow

1. The user submits source code through the Flask Backend.
2. The Backend uploads the source code to Amazon S3.
3. The Backend creates a submission record in DynamoDB with status `QUEUED`.
4. The Backend sends a message to Amazon SQS.
5. The Worker running on ECS Fargate receives the message.
6. The Worker processes an allowed safe job.
7. The Worker updates the submission status and result in DynamoDB.
8. The Backend can retrieve the submission status through its API.

## 3. AWS Resources

| Service | Resource |
|---|---|
| AWS Region | `us-east-1` |
| Amazon ECR | `oj-grading-worker` |
| Amazon ECS Cluster | `oj-cluster` |
| ECS Task Definition | `oj-worker-task` |
| Amazon SQS | `oj-submission-queue` |
| Amazon DynamoDB | `oj-submissions` |
| Amazon S3 | `oj-submissions-386611958170-us-east-1-an` |
| CloudWatch Log Group | `/ecs/oj-worker-task` |

The DynamoDB table uses `submission_id` as its String partition key.

## 4. Project Structure

```text
online-judge-week2/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── aws_services.py
│   │   └── routes.py
│   ├── .env.example
│   ├── requirements.txt
│   └── run.py
├── worker/
│   ├── __init__.py
│   └── main.py
├── schemas/
│   └── sqs-message.json
├── docs/
│   ├── api-contract.md
│   ├── iam-policy-example.json
│   ├── week2-checklist.md
│   ├── week2-worklog.md
│   └── worker-design.md
├── evidence/
│   ├── README.md
│   └── AWS and Backend screenshots
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
└── README.md
```

## 5. Backend Setup

### Requirements

- Python 3.11 or later
- pip
- AWS Academy credentials
- Access to the configured AWS resources

### Install Dependencies

Open PowerShell in the project directory.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If the virtual environment already exists at the project root, activate that environment instead of creating another one.

### Configure Environment Variables

Copy the example configuration:

```powershell
Copy-Item .env.example .env
```

Update the values in `.env` if your AWS resource configuration changes.

Do not store AWS Access Keys, Secret Keys, or Session Tokens in the repository.

AWS Academy credentials should be configured in the current PowerShell session using the temporary credentials provided by AWS Academy.

### Start the Backend

From the project root:

```powershell
python .\backend\run.py
```

The default local address is:

```text
http://127.0.0.1:5000
```

## 6. Backend API

The current Backend provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check Backend availability |
| POST | `/api/submissions` | Submit source code |
| GET | `/api/submissions/<submission_id>` | Retrieve submission status |

### Health Check

```powershell
Invoke-RestMethod `
    -Uri "http://127.0.0.1:5000/api/health" `
    -Method Get
```

### Submit a Submission

```powershell
$body = @{
    problemId = "problem-safe-demo-001"
    language = "python"
    sourceCode = "print(1 + 1)"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:5000/api/submissions" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

The Backend returns a submission ID and an initial status of `QUEUED`.

### Retrieve Submission Status

Replace the example ID with the actual `submissionId` returned by the submit API.

```powershell
Invoke-RestMethod `
    -Uri "http://127.0.0.1:5000/api/submissions/YOUR_SUBMISSION_ID" `
    -Method Get
```

## 7. Worker Processing

The Worker supports two safe job types:

- `healthcheck`: Checks whether the worker can receive and process a message.
- `safe_demo`: Performs a fixed demonstration calculation.

For the current demonstration, the worker calculates:

```text
2 + 3 = 5
```

The Worker updates the submission record in DynamoDB after successful processing.

The Worker does not download, compile, execute, or evaluate submitted source code. The `sourceObjectKey` field is currently metadata only.

## 8. Local Docker Test

Build the Docker image:

```powershell
docker build -t oj-grading-worker:week2 .
```

Run the worker in mock mode:

```powershell
docker run --rm -e MOCK_MODE=true oj-grading-worker:week2
```

The expected log contains:

```text
MOCK_JOB_COMPLETED
```

## 9. Testing Results

The following functions have been tested in the Week 2 prototype:

- Backend health check.
- Submission creation through the Flask API.
- Source code upload to Amazon S3.
- Submission message delivery through Amazon SQS.
- Worker deployment and startup on ECS Fargate.
- Worker processing of `healthcheck` and `safe_demo`.
- Submission status update in DynamoDB.
- Worker logs in Amazon CloudWatch.
- Retrieval of submission status through the Backend API.

The `safe_demo` test returned the demonstration result `sum = 5`.

These tests demonstrate the integration of the Backend and AWS processing infrastructure. They do not demonstrate actual execution or grading of user-submitted code.

## 10. Current Limitations and Future Work

The following features are not yet implemented or validated:

- Actual source code compilation and execution.
- Secure sandbox isolation for untrusted code.
- Worker retrieval of source code from Amazon S3.
- API Gateway integration.
- Dead Letter Queue (DLQ) configuration and testing.
- Real programming problem evaluation and scoring.

These features require additional implementation and security validation before the system can be used as a real online judge.

## 11. Documentation and Evidence

Additional technical documentation is available in the `docs/` directory:

- `api-contract.md`: Backend API contract.
- `worker-design.md`: Worker design and processing behavior.
- `week2-checklist.md`: Week 2 implementation checklist.
- `week2-worklog.md`: Actual work log.
- `sqs-message.json`: SQS message schema in the `schemas/` directory.

Screenshots of AWS infrastructure and Backend testing are available in the `evidence/` directory.

See `evidence/README.md` for the screenshot descriptions.

## 12. Security Notes

- Never commit AWS credentials or temporary session tokens.
- Use AWS Academy temporary credentials.
- Do not execute untrusted user-submitted code in the current prototype.
- A separate secure sandbox must be designed and validated before implementing actual code execution.