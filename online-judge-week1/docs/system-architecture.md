# 2. System Architecture

## 2.1 Proposed architecture

The system is separated into an application layer, an asynchronous job-processing layer, an execution layer, and a persistence layer.

1. The user submits source code through the web application.
2. API Gateway exposes the backend API.
3. The backend validates the request, creates a submission record, stores source data where appropriate, and sends a job message to SQS.
4. An ECS worker consumes the SQS message.
5. The worker prepares an isolated sandbox and runs the submitted program against the required test cases.
6. The worker records the verdict and execution metadata in DynamoDB.
7. The web application retrieves the result through the backend API.

## 2.2 Architecture diagram

```mermaid
flowchart TB
    subgraph Client
        U[User]
        WEB[Web application]
        U --> WEB
    end

    subgraph AWS["AWS account / permitted Region"]
        APIGW[Amazon API Gateway]
        API[Backend API]
        Q[(Amazon SQS)]
        ECR[(Amazon ECR)]
        ECS[ECS grading worker]
        SANDBOX[Isolated code execution sandbox]
        DDB[(Amazon DynamoDB)]
        S3[(Amazon S3)]
        CW[Amazon CloudWatch]

        WEB --> APIGW
        APIGW --> API
        API --> DDB
        API --> S3
        API --> Q
        Q --> ECS
        ECR -. worker image .-> ECS
        ECS --> SANDBOX
        SANDBOX --> ECS
        ECS --> DDB
        ECS --> S3
        API -. logs/metrics .-> CW
        ECS -. logs/metrics .-> CW
    end

    WEB -. retrieve status/result .-> APIGW
```

## 2.3 Component responsibilities

| Component | Responsibility |
|---|---|
| Web application | Submission form, submission history, status and result display. |
| API Gateway | Public API entry point and request routing. |
| Backend API | Input validation, submission creation, queue publishing, result retrieval. |
| Amazon SQS | Buffers grading jobs and decouples API traffic from worker capacity. |
| Amazon ECS | Runs and manages containerized grading workers. |
| Amazon ECR | Stores versioned worker container images. |
| Sandbox | Executes untrusted code under strict isolation and resource limits. |
| Amazon DynamoDB | Stores submission metadata, status, verdict, and scoring data. |
| Amazon S3 | Stores source files, test-case files, or other objects where appropriate. |
| Amazon CloudWatch | Collects application/worker logs and operational metrics. |

## 2.4 Submission sequence

```mermaid
sequenceDiagram
    actor User
    participant Web as Web App
    participant API as Backend API
    participant DB as DynamoDB
    participant S3 as S3
    participant Q as SQS
    participant Worker as ECS Worker
    participant Box as Sandbox

    User->>Web: Submit source code
    Web->>API: POST /submissions
    API->>S3: Store source (if designed to use S3)
    API->>DB: Create submission = QUEUED
    API->>Q: Send grading message
    API-->>Web: Return submission ID
    Q->>Worker: Deliver job
    Worker->>DB: Update status = RUNNING
    Worker->>S3: Read source and test data
    Worker->>Box: Execute within limits
    Box-->>Worker: Exit code, output, resource usage
    Worker->>DB: Save verdict and result
    Web->>API: GET /submissions/{id}
    API->>DB: Read result
    API-->>Web: Return status and verdict
```

## 2.5 Sandbox security boundary

The sandbox is the highest-risk component because it runs code supplied by users.

Required controls:
- No outbound or inbound network connectivity for the code-execution environment.
- No AWS IAM role, instance profile, access key, or other cloud credential exposed to the executed process.
- CPU, memory, wall-clock time, process count, file size, and output size limits.
- A fresh or cleaned execution environment for each job.
- Non-privileged execution; avoid privileged containers and unnecessary Linux capabilities.
- Read-only base filesystem where practical; temporary writable workspace only.
- Do not mount Docker socket or host-sensitive paths into the sandbox.
- Validate the isolation mechanism before accepting untrusted submissions.

**Important:** ECS is the worker orchestration layer; the security properties of the sandbox must be designed and tested separately. The final implementation must document exactly how network isolation, credential isolation, and resource limits are enforced.

## 2.6 Design decisions to validate during implementation

| Decision | Initial direction | Validation needed |
|---|---|---|
| ECS launch type | EC2 or Fargate, depending on Learner Lab permissions and isolation requirements | Confirm service availability, quotas, and sandbox controls. |
| Queue model | SQS standard queue for asynchronous jobs | Define retry count, visibility timeout, and dead-letter queue. |
| Result store | DynamoDB | Finalize partition/sort keys and item schema. |
| Object storage | S3 | Define bucket policy, encryption, retention, and access paths. |
| Worker scaling | Scale workers based on queue depth, if supported within lab constraints | Confirm metrics, scaling permissions, and budget. |
| API implementation | Backend service behind API Gateway | Select runtime/framework and deployment approach. |
