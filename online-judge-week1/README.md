# Online Programming Grading System (Online Judge)

**Group:** Domain Apps  
**Course:** Cloud Computing – Đợt 2, HK1 2026–2027  
**Student:** Hoàng Gia Kiệt – 24110265  
**Instructor:** Huỳnh Xuân Phụng

## Project overview

An online judge system that accepts source-code submissions, places grading jobs in a queue, executes untrusted code in an isolated sandbox, compares program output with test cases, and stores grading results.

## Week 1 scope

This repository contains the Week 1 analysis and design deliverables:

- Requirements and AWS service mapping.
- Proposed system architecture and submission-processing flow.
- Sandbox security requirements.
- AWS Learner Lab foundation checklist and resource/tag conventions.
- Week 1 work log and Week 2 implementation plan.

> **Status:** Week 1 design/documentation baseline. AWS resources are not claimed as deployed by these documents. Add console/CLI screenshots and actual resource IDs after creating resources in Learner Lab.

## Architecture at a glance

```mermaid
flowchart LR
    U[User] --> WEB[Web application]
    WEB --> API[Amazon API Gateway]
    API --> APP[Backend API]
    APP --> DB[(DynamoDB: submission metadata)]
    APP --> Q[Amazon SQS]
    APP --> S3[(Amazon S3: source and test files)]
    Q --> W[ECS grading worker]
    W --> SB[Isolated execution sandbox]
    SB --> W
    W --> DB
    WEB -->|poll result| API
```

See [architecture/system-architecture.md](docs/system-architecture.md) for details.

## Repository structure

```text
.
├── README.md
├── .gitignore
├── docs/
│   ├── requirements.md
│   ├── system-architecture.md
│   ├── aws-foundation.md
│   ├── week1-worklog.md
│   └── week2-plan.md
└── architecture/
    └── online-judge-architecture.mmd
```

## Suggested Git workflow

```bash
git add .
git commit -m "docs: complete week 1 analysis and architecture"
git push origin main
```

## Important implementation note

The sandbox must execute untrusted code without network access and without AWS credentials/IAM permissions. Do not treat a normal ECS task definition alone as proof that these properties are enforced. Validate the selected execution design and its isolation controls before running untrusted submissions.
