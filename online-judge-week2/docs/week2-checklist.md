# Week 2 checklist

- [x] ECR repository `oj-grading-worker` created in `us-east-1`
- [x] Worker image built and mock-tested locally (record genuine evidence)
- [x] SQS Standard queue created
- [x] DynamoDB table created with `submission_id` String partition key
- [x] S3 bucket created (record full bucket name)
- [x] Worker image pushed to ECR
- [ ] Confirm LabRole permissions for SQS and DynamoDB
- [ ] Create ECS task definition and run worker (only after role permissions are confirmed)
- [ ] Verify CloudWatch logs
- [ ] Send a safe demo message and verify DynamoDB update
- [ ] Finalize API contract and Backend integration
- [ ] Save genuine evidence, actual work sessions, and Git commit hashes

Do not mark an item complete without real verification.
