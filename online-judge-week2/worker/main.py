import json
import logging
import os
import signal
import sys
import time
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("oj-worker")

MOCK = os.getenv("MOCK_MODE", "false").lower() == "true"
REGION = os.getenv("AWS_REGION", "us-east-1")
QUEUE_URL = os.getenv("SQS_QUEUE_URL", "")
TABLE_NAME = os.getenv("DDB_TABLE", "")
running = True
ALLOWED_JOB_TYPES = {"healthcheck", "safe_demo"}


def shutdown(signum, frame):
    global running
    log.info("Shutdown signal %s received", signum)
    running = False


signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)


def validate(body):
    if not isinstance(body, dict):
        raise ValueError("Message must be a JSON object")

    required = ("submissionId", "problemId", "language", "sourceObjectKey", "submittedAt", "jobType")
    for key in required:
        if key not in body:
            raise ValueError(f"Missing field: {key}")

    for key in ("submissionId", "problemId", "language", "sourceObjectKey", "submittedAt", "jobType"):
        if not isinstance(body[key], str) or not body[key].strip():
            raise ValueError(f"{key} must be a non-empty string")

    if body["jobType"] not in ALLOWED_JOB_TYPES:
        raise ValueError("jobType not allowed in safe prototype")

    if body["jobType"] == "safe_demo":
        values = body.get("demoValues", [2, 3])
        if (
            not isinstance(values, list)
            or len(values) != 2
            or any(type(v) is not int for v in values)
        ):
            raise ValueError("demoValues must contain exactly two integers")

    return body


def process(body):
    # Fixed demo operations only. Never execute sourceObjectKey or user-provided code.
    if body["jobType"] == "healthcheck":
        result = {"message": "worker is healthy"}
    else:
        values = body.get("demoValues", [2, 3])
        result = {"sum": values[0] + values[1]}

    return {
        "status": "COMPLETED",
        "result": result,
        "completed_at": datetime.now(timezone.utc).isoformat(),
    }


def make_demo_message():
    return {
        "submissionId": "local-demo-001",
        "problemId": "safe-demo-problem",
        "language": "python",
        "sourceObjectKey": "submissions/local-demo-001/source.py",
        "submittedAt": datetime.now(timezone.utc).isoformat(),
        "jobType": "safe_demo",
        "demoValues": [2, 3],
    }


def run_mock():
    body = validate(make_demo_message())
    outcome = process(body)
    log.info(
        "MOCK_JOB_COMPLETED %s",
        json.dumps({"submissionId": body["submissionId"], **outcome}),
    )
    log.info("Mock mode finished; no AWS resources were accessed.")


def run_aws():
    if not QUEUE_URL or not TABLE_NAME:
        raise RuntimeError("SQS_QUEUE_URL and DDB_TABLE are required")

    sqs = boto3.client("sqs", region_name=REGION)
    table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE_NAME)
    log.info("Worker started in region=%s queue=%s table=%s", REGION, QUEUE_URL, TABLE_NAME)

    while running:
        try:
            response = sqs.receive_message(
                QueueUrl=QUEUE_URL,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=10,
                VisibilityTimeout=60,
            )
            for msg in response.get("Messages", []):
                try:
                    body = validate(json.loads(msg["Body"]))
                    outcome = process(body)
                    table.update_item(
                        Key={"submission_id": body["submissionId"]},
                        UpdateExpression="SET #st=:st, #rs=:rs, updated_at=:ts",
                        ExpressionAttributeNames={"#st": "status", "#rs": "result"},
                        ExpressionAttributeValues={
                            ":st": outcome["status"],
                            ":rs": outcome["result"],
                            ":ts": outcome["completed_at"],
                        },
                    )
                    sqs.delete_message(
                        QueueUrl=QUEUE_URL,
                        ReceiptHandle=msg["ReceiptHandle"],
                    )
                    log.info("JOB_COMPLETED submissionId=%s", body["submissionId"])
                except (ValueError, json.JSONDecodeError) as exc:
                    log.error("INVALID_MESSAGE: %s", exc)
                    # Delete malformed/unsupported messages to avoid an endless poison-message loop.
                    sqs.delete_message(
                        QueueUrl=QUEUE_URL,
                        ReceiptHandle=msg["ReceiptHandle"],
                    )
                except (ClientError, BotoCoreError):
                    # Do not delete the message; SQS can redeliver it after visibility timeout.
                    log.exception("AWS processing error; message retained for retry")
        except (ClientError, BotoCoreError):
            log.exception("SQS polling failed")
            time.sleep(5)

    log.info("Worker stopped")


if __name__ == "__main__":
    try:
        run_mock() if MOCK else run_aws()
    except Exception:
        log.exception("Worker failed")
        sys.exit(1)
