# 3. AWS Foundation Plan (Week 1)

> This document is a preparation and verification checklist. Mark an item complete only after checking it in the AWS Learner Lab console or CLI.

## 3.1 Region and account constraints

- Use only `us-east-1` or `us-west-2`, as specified by the project.
- Use the AWS Learner Lab-provided role/profile where required.
- Do not create new IAM users or roles if prohibited by the lab.
- Check service availability, quotas, and budget before provisioning resources.
- Record Account ID, Region, timestamp, and resource identifiers in evidence.

## 3.2 Proposed resource inventory

| Resource | Proposed name | Purpose | Week 1 status |
|---|---|---|---|
| VPC | `oj-vpc` | Network boundary for application components | Design/check before creation |
| Public/private subnets | `oj-public-*`, `oj-private-*` | Separate ingress/application and worker workloads as supported | Design |
| Security Groups | `oj-api-sg`, `oj-worker-sg` | Restrict traffic between components | Design |
| S3 bucket | `oj-submissions-<unique-suffix>` | Store source/test objects if required | Design/check availability |
| ECR repository | `oj-grading-worker` | Store grading worker image | Design/check availability |
| SQS queue | `oj-grading-queue` | Buffer grading jobs | Design/check availability |
| DynamoDB table | `oj-submissions` | Store submission metadata and results | Design/check availability |
| ECS cluster | `oj-grading-cluster` | Run grading workers | Design/check availability |
| CloudWatch log group | `/online-judge/worker` | Worker logs | Design |

Names are proposals, not evidence that these resources already exist. S3 bucket names must be globally unique; append a unique suffix when creating one.

## 3.3 Network design principles

- Keep the worker/execution environment in private networking where the selected deployment model supports it.
- Do not provide a route from the sandbox to the public Internet.
- Separate public API ingress from worker execution.
- Restrict security-group rules to the minimum required source and destination.
- Avoid opening SSH/RDP to the Internet.
- Verify whether required AWS service endpoints or controlled backend paths are compatible with the strict “no network access” sandbox requirement. The sandbox itself must not reach them.

## 3.4 IAM and credential handling

- Inspect the Learner Lab-provided `LabRole` / `LabInstanceProfile`.
- Use only the supplied role/profile where permitted and necessary for infrastructure components.
- Apply least privilege to backend and worker infrastructure roles.
- Do not pass credentials, environment variables containing secrets, or instance metadata access to submitted programs.
- The sandbox process must have no IAM permissions.
- Do not commit AWS credentials, `.env` secrets, access keys, or account-sensitive data to Git.

## 3.5 Tag convention

Apply tags to supported resources:

| Key | Value |
|---|---|
| `Project` | `OnlineJudge` |
| `Owner` | `24110265` |
| `Environment` | `LearnerLab` |

If a tag operation is blocked by Learner Lab policy, record the limitation and verify tags on each resource using the supported console/CLI method.

## 3.6 Evidence checklist

For each resource actually created, capture:
- AWS Console or CLI screenshot.
- Account ID (mask sensitive portions if required by course policy).
- Region.
- Resource name and resource ID.
- Date/time of capture.
- Relevant configuration (network rules, tags, queue settings, table settings, etc.).

Do not include secret keys, session tokens, passwords, or unredacted credentials in screenshots or Git.

## 3.7 Cleanup and cost control

- Stop/delete resources when not needed and when permitted by the assignment.
- Check for billable resources such as NAT Gateway, load balancers, running EC2 instances, and provisioned capacity.
- Remove unused test images, objects, queues, and log data according to project needs.
- Record estimated or actual cost at the end of the project.
