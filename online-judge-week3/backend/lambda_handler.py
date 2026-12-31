import base64

from app import create_app
from werkzeug.test import EnvironBuilder
from werkzeug.wrappers import Response


app = create_app()


def lambda_handler(event, context):
    """
    Adapt API Gateway HTTP API (payload format 2.0)
    requests to the existing Flask WSGI application.
    """

    request_context = event.get("requestContext", {})
    http_context = request_context.get("http", {})

    method = http_context.get("method", "GET")
    path = event.get("rawPath", "/")
    query_string = event.get("rawQueryString", "")
    headers = event.get("headers") or {}

    body = event.get("body")

    if body is None:
        body_bytes = b""
    elif event.get("isBase64Encoded", False):
        body_bytes = base64.b64decode(body)
    else:
        body_bytes = body.encode("utf-8")

    builder = EnvironBuilder(
        path=path,
        method=method,
        headers=headers,
        query_string=query_string,
        data=body_bytes
    )

    environ = builder.get_environ()

    try:
        response = Response.from_app(app, environ)

        response_body = response.get_data()
        content_type = response.headers.get("Content-Type", "")

        is_text = (
            content_type.startswith("text/")
            or "json" in content_type
            or "xml" in content_type
        )

        if is_text:
            response_body_output = response_body.decode("utf-8")
            encoded = False
        else:
            response_body_output = base64.b64encode(
                response_body
            ).decode("ascii")
            encoded = True

        return {
            "statusCode": response.status_code,
            "headers": dict(response.headers),
            "body": response_body_output,
            "isBase64Encoded": encoded
        }

    finally:
        builder.close()
