
import os
import boto3
from botocore.exceptions import ClientError


AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET = os.getenv("S3_BUCKET")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL")
DDB_TABLE = os.getenv("DDB_TABLE")

# AWS clients
s3_client = boto3.client("s3", region_name=AWS_REGION)
sqs_client = boto3.client("sqs", region_name=AWS_REGION)
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

submissions_table = dynamodb.Table(DDB_TABLE) if DDB_TABLE else None


def save_source_code(submission_id, source_code):
    """Save submitted source code to S3."""
    object_key = f"submissions/{submission_id}/source.py"

    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=object_key,
        Body=source_code.encode("utf-8"),
        ContentType="text/plain"
    )

    return object_key


def create_submission_record(submission):
    """Create a submission record in DynamoDB."""
    if submissions_table is None:
        raise RuntimeError("DDB_TABLE is not configured")

    submissions_table.put_item(
        Item=submission,
        ConditionExpression="attribute_not_exists(submission_id)"
    )


def send_submission_message(message):
    """Send a submission message to SQS."""
    if not SQS_QUEUE_URL:
        raise RuntimeError("SQS_QUEUE_URL is not configured")

    import json

    sqs_client.send_message(
        QueueUrl=SQS_QUEUE_URL,
        MessageBody=json.dumps(message)
    )


def get_submission_record(submission_id):
    """Retrieve a submission record from DynamoDB."""
    if submissions_table is None:
        raise RuntimeError("DDB_TABLE is not configured")

    response = submissions_table.get_item(
        Key={"submission_id": submission_id}
    )

    return response.get("Item")


def delete_source_code(object_key):
    """Delete a source object from S3."""
    s3_client.delete_object(
        Bucket=S3_BUCKET,
        Key=object_key
    )
