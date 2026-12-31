
import hashlib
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
S3_BUCKET = os.getenv("S3_BUCKET", "")
MAX_SOURCE_SIZE = int(os.getenv("MAX_SOURCE_SIZE", "102400"))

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

    required = (
        "submissionId",
        "problemId",
        "language",
        "sourceObjectKey",
        "submittedAt",
        "jobType",
    )

    for key in required:
        if key not in body:
            raise ValueError(f"Missing field: {key}")

        if not isinstance(body[key], str) or not body[key].strip():
            raise ValueError(f"{key} must be a non-empty string")

    if body["jobType"] not in ALLOWED_JOB_TYPES:
        raise ValueError("jobType not allowed")

    submission_id = body["submissionId"]
    source_key = body["sourceObjectKey"]

    expected_prefix = f"submissions/{submission_id}/"

    if not source_key.startswith(expected_prefix):
        raise ValueError("Invalid sourceObjectKey prefix")

    if "\\" in source_key or ".." in source_key.split("/"):
        raise ValueError("Invalid sourceObjectKey path")

    if body["jobType"] == "safe_demo":
        values = body.get("demoValues", [2, 3])

        if (
            not isinstance(values, list)
            or len(values) != 2
            or any(type(v) is not int for v in values)
        ):
            raise ValueError("demoValues must contain exactly two integers")

    return body


def download_source(s3, body):
    if not S3_BUCKET:
        raise RuntimeError("S3_BUCKET is required")

    key = body["sourceObjectKey"]

    response = s3.get_object(
        Bucket=S3_BUCKET,
        Key=key,
    )

    content_length = response.get("ContentLength", 0)

    if content_length > MAX_SOURCE_SIZE:
        raise ValueError(
            f"Source file exceeds maximum size of {MAX_SOURCE_SIZE} bytes"
        )

    raw_content = response["Body"].read(MAX_SOURCE_SIZE + 1)

    if len(raw_content) > MAX_SOURCE_SIZE:
        raise ValueError("Source file exceeds maximum allowed size")

    if not raw_content:
        raise ValueError("Source file is empty")

    try:
        source_text = raw_content.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Source file must use UTF-8 encoding")

    source_hash = hashlib.sha256(raw_content).hexdigest()

    return {
        "source_size": len(raw_content),
        "source_sha256": source_hash,
        "source_encoding": "UTF-8",
        "source_object_key": key,
    }


def process(body, s3=None):
    # Healthcheck does not need to download a submission.
    if body["jobType"] == "healthcheck":
        result = {
            "message": "worker is healthy",
            "execution_status": "NOT_EXECUTED",
        }

    else:
        if s3 is None:
            raise RuntimeError("S3 client is required for safe_demo")

        source_metadata = download_source(s3, body)

        values = body.get("demoValues", [2, 3])

        result = {
            "sum": values[0] + values[1],
            "execution_status": "NOT_EXECUTED",
            "source_metadata": source_metadata,
        }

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

    # Mock mode only tests the fixed demo operation.
    values = body.get("demoValues", [2, 3])

    outcome = {
        "status": "COMPLETED",
        "result": {
            "sum": values[0] + values[1],
            "execution_status": "NOT_EXECUTED",
            "source_metadata": None,
        },
        "completed_at": datetime.now(timezone.utc).isoformat(),
    }

    log.info(
        "MOCK_JOB_COMPLETED %s",
        json.dumps({"submissionId": body["submissionId"], **outcome}),
    )
    log.info("Mock mode finished; no AWS resources were accessed.")


def run_aws():
    if not QUEUE_URL or not TABLE_NAME or not S3_BUCKET:
        raise RuntimeError(
            "SQS_QUEUE_URL, DDB_TABLE and S3_BUCKET are required"
        )

    sqs = boto3.client("sqs", region_name=REGION)
    s3 = boto3.client("s3", region_name=REGION)
    table = boto3.resource(
        "dynamodb",
        region_name=REGION,
    ).Table(TABLE_NAME)

    log.info(
        "Worker started region=%s queue=%s table=%s bucket=%s max_source_size=%s",
        REGION,
        QUEUE_URL,
        TABLE_NAME,
        S3_BUCKET,
        MAX_SOURCE_SIZE,
    )

    while running:
        try:
            response = sqs.receive_message(
                QueueUrl=QUEUE_URL,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=10,
                VisibilityTimeout=120,
            )

            for msg in response.get("Messages", []):
                try:
                    body = validate(json.loads(msg["Body"]))

                    outcome = process(body, s3=s3)

                    table.update_item(
                        Key={"submission_id": body["submissionId"]},
                        UpdateExpression=(
                            "SET #st=:st, #rs=:rs, updated_at=:ts"
                        ),
                        ExpressionAttributeNames={
                            "#st": "status",
                            "#rs": "result",
                        },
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

                    log.info(
                        "JOB_COMPLETED submissionId=%s",
                        body["submissionId"],
                    )

                except (ValueError, json.JSONDecodeError) as exc:
                    log.error("INVALID_MESSAGE: %s", exc)

                    sqs.delete_message(
                        QueueUrl=QUEUE_URL,
                        ReceiptHandle=msg["ReceiptHandle"],
                    )

                except (ClientError, BotoCoreError):
                    # Keep message for SQS retry / DLQ handling.
                    log.exception(
                        "AWS processing error; message retained for retry"
                    )

                except Exception:
                    log.exception(
                        "Unexpected processing error; message retained"
                    )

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
