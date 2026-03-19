import json
from types import SimpleNamespace

from lambda_fn.handler import lambda_handler


class DummyS3Client:
    def __init__(self, content_bytes: bytes):
        self._content = content_bytes

    def get_object_bytes(self, bucket: str, key: str) -> bytes:
        assert bucket == "my-bucket"
        assert key == "config.json"
        return self._content


def test_lambda_handler_success():
    cfg = {
        "bucket_name": "my-bucket",
        "source": {"file_path": "a"},
        "destination": {"file_path": "b"},
        "tags": [{"key": "k", "new_value": "v"}],
    }
    payload = json.dumps(cfg).encode("utf-8")
    s3 = DummyS3Client(payload)

    # SQS-wrapped EventBridge body
    eb_event = {"detail": {"bucket": {"name": "my-bucket"}, "object": {"key": "config.json"}}}
    event = {"Records": [{"messageId": "1", "body": json.dumps(eb_event)}]}

    resp = lambda_handler(event, None, s3_client=s3)
    assert "results" in resp
    assert resp["results"][0]["status"] == "ok"
    assert resp["results"][0]["result"]["status"] == "processed"


def test_lambda_handler_invalid_json():
    s3 = DummyS3Client(b"not-json")
    eb_event = {"detail": {"bucket": {"name": "my-bucket"}, "object": {"key": "config.json"}}}
    event = {"Records": [{"messageId": "1", "body": json.dumps(eb_event)}]}

    resp = lambda_handler(event, None, s3_client=s3)
    assert resp["results"][0]["status"] == "error"
    assert "failed to parse JSON from S3 object" in resp["results"][0]["error"]


def test_lambda_handler_sqs_wrapped_event():
    cfg = {
        "bucket_name": "my-bucket",
        "source": {"file_path": "a"},
        "destination": {"file_path": "b"},
        "tags": [{"key": "k", "new_value": "v"}],
    }
    payload = json.dumps(cfg).encode("utf-8")
    s3 = DummyS3Client(payload)

    # EventBridge event serialized into SQS body
    eb_event = {"detail": {"bucket": {"name": "my-bucket"}, "object": {"key": "config.json"}}}
    event = {"Records": [{"body": json.dumps(eb_event)}]}

    resp = lambda_handler(event, None, s3_client=s3)
    assert resp["results"][0]["status"] == "ok"
    assert resp["results"][0]["result"]["status"] == "processed"
