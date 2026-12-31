
import uuid
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

from .aws_services import (
    save_source_code,
    create_submission_record,
    send_submission_message,
    get_submission_record,
    delete_source_code,
)

api = Blueprint("api", __name__, url_prefix="/api")


@api.route("/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "message": "Online Judge Backend is running"
    }), 200


@api.route("/submissions", methods=["POST"])
def create_submission():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    problem_id = data.get("problemId")
    language = data.get("language")
    source_code = data.get("sourceCode")

    if not all(isinstance(value, str) and value.strip()
               for value in [problem_id, language, source_code]):
        return jsonify({
            "error": "problemId, language and sourceCode are required"
        }), 400

    if len(source_code.encode("utf-8")) > 100_000:
        return jsonify({"error": "Source code exceeds 100 KB"}), 413

    submission_id = str(uuid.uuid4())
    submitted_at = datetime.now(timezone.utc).isoformat()

    source_object_key = f"submissions/{submission_id}/source.py"

    record = {
        "submission_id": submission_id,
        "problem_id": problem_id,
        "language": language,
        "source_object_key": source_object_key,
        "submitted_at": submitted_at,
        "status": "QUEUED",
    }

    message = {
        "submissionId": submission_id,
        "problemId": problem_id,
        "language": language,
        "sourceObjectKey": source_object_key,
        "submittedAt": submitted_at,
        "jobType": "safe_demo",
        "demoValues": [2, 3],
    }

    try:
        actual_key = save_source_code(submission_id, source_code)

        try:
            create_submission_record(record)
        except Exception:
            delete_source_code(actual_key)
            raise

        try:
            send_submission_message(message)
        except Exception:
            # Avoid leaving a submission marked QUEUED
            # when the queue operation fails.
            from .aws_services import submissions_table

            submissions_table.update_item(
                Key={"submission_id": submission_id},
                UpdateExpression="SET #s = :status",
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={":status": "FAILED"},
            )
            raise

        return jsonify({
            "submissionId": submission_id,
            "status": "QUEUED",
            "message": "Submission accepted"
        }), 202

    except Exception:
        return jsonify({
            "error": "Could not create submission"
        }), 500


@api.route("/submissions/<submission_id>", methods=["GET"])
def retrieve_submission(submission_id):
    try:
        submission = get_submission_record(submission_id)

        if not submission:
            return jsonify({"error": "Submission not found"}), 404

        return jsonify({
            "submissionId": submission.get("submission_id"),
            "problemId": submission.get("problem_id"),
            "language": submission.get("language"),
            "status": submission.get("status"),
            "verdict": submission.get("verdict"),
            "score": submission.get("score"),
        }), 200

    except Exception:
        return jsonify({
            "error": "Could not retrieve submission"
        }), 500
