# 1. Requirements Analysis

## 1.1 Objective

Build an Online Programming Grading System that allows a user to submit source code through a web application. The system processes submissions asynchronously, executes code in an isolated environment, evaluates output against test cases, and returns a grading result.

## 1.2 Main actors

| Actor | Responsibility |
|---|---|
| User / contestant | Selects a problem and programming language, submits source code, views the result. |
| Web application | Provides the submission interface and displays status/results. |
| Backend API | Validates requests, creates submission records, and queues grading jobs. |
| Grading worker | Retrieves jobs, prepares execution, evaluates test cases, and records results. |
| Administrator / problem setter | Manages problem statements and test data (future extension unless required in the current scope). |

## 1.3 Functional requirements

1. Accept a submission containing a problem identifier, programming language, and source code.
2. Validate required input and create a unique submission identifier.
3. Enqueue a grading job so that request handling is separated from code execution.
4. Execute the submitted program against configured test cases.
5. Enforce execution limits, including CPU, memory, and time.
6. Compare program output with expected output and determine a verdict.
7. Store submission status and grading results.
8. Allow the web application to retrieve and display the result.
9. Support a leaderboard based on stored grading data (scope and ranking rules to be finalized).

## 1.4 Non-functional and security requirements

| Requirement | Description |
|---|---|
| Isolation | User-submitted code is untrusted and must execute in an isolated sandbox. |
| No network | The sandbox must not have network access. |
| No IAM permissions | The sandbox process must not receive AWS credentials or IAM permissions. |
| Resource limits | CPU, memory, execution time, and output size must be limited. |
| Asynchronous processing | SQS separates submission intake from worker execution. |
| Reliability | Failed or interrupted jobs should be detectable and handled without silently losing submissions. |
| Observability | Logs and metrics should support debugging and operational monitoring. |
| Cost control | Use only permitted AWS Regions and Learner Lab resource limits; clean up resources after sessions. |

## 1.5 Expected inputs and outputs

**Inputs**
- Problem ID.
- Programming language / runtime.
- Submitted source code.
- Submission ID and related metadata.
- Test-case data and expected outputs.

**Outputs**
- Submission status (Queued, Running, Completed, Failed).
- Verdict (for example: Accepted, Wrong Answer, Compile Error, Runtime Error, Time Limit Exceeded, Memory Limit Exceeded).
- Execution duration and resource usage, where available.
- Per-test-case result and final score, according to the grading rules.

## 1.6 Acceptance criteria for the project

- A user can submit source code and receive a submission ID.
- A job is placed on SQS and processed by a worker.
- The worker runs code in the approved isolated execution design.
- Test-case results are evaluated and persisted.
- The user can retrieve the final verdict.
- Evidence demonstrates that network access and IAM credentials are unavailable to the sandbox.
- The system can be demonstrated and its AWS costs/resources can be explained.
