import json
from typing import List, Optional

from .validator import validate_config, ValidationError
from .s3client import S3Client


def _extract_s3_from_eventbridge(evt: dict) -> Optional[tuple]:
    """Extract S3 bucket/key from an EventBridge event dict (evt['detail']).

    Expects EventBridge S3 detail structure: {'bucket': {'name': ...}, 'object': {'key': ...}}
    Returns (bucket, key) or None.
    """
    if not isinstance(evt, dict):
        return None
    detail = evt.get("detail")
    if not isinstance(detail, dict):
        return None
    b = detail.get("bucket", {}).get("name")
    k = detail.get("object", {}).get("key")
    if b and k:
        return b, k
    return None


def process_config(cfg: dict):
    """Placeholder for downstream processing once config is validated."""
    return {"status": "processed", "bucket_name": cfg.get("bucket_name")}


def lambda_handler(event, context, s3_client: Optional[S3Client] = None):
    """Lambda entry point for SQS batch of EventBridge messages.

    Each SQS record must have a JSON `body` containing the EventBridge event.
    This function processes every record and returns a per-record result list.
    """
    records = event.get("Records")
    if not isinstance(records, list) or not records:
        raise RuntimeError("Expected SQS event with Records list")

    s3_client = s3_client or S3Client()
    results: List[dict] = []

    for idx, rec in enumerate(records):
        rec_id = rec.get("messageId") or str(idx)
        body = rec.get("body")
        if not isinstance(body, str):
            results.append({"recordId": rec_id, "status": "error", "error": "missing or invalid body"})
            continue

        try:
            evt = json.loads(body)
        except Exception as e:
            results.append({"recordId": rec_id, "status": "error", "error": f"invalid JSON body: {e}"})
            continue

        pair = _extract_s3_from_eventbridge(evt)
        if not pair:
            results.append({"recordId": rec_id, "status": "error", "error": "could not extract S3 bucket/key from EventBridge body"})
            continue

        bucket, key = pair

        try:
            raw = s3_client.get_object_bytes(bucket, key)
        except Exception as e:
            results.append({"recordId": rec_id, "status": "error", "error": f"failed to get S3 object: {e}"})
            continue

        try:
            cfg = json.loads(raw.decode("utf-8"))
        except Exception as e:
            results.append({"recordId": rec_id, "status": "error", "error": f"failed to parse JSON from S3 object: {e}"})
            continue

        try:
            validate_config(cfg)
        except ValidationError as e:
            results.append({"recordId": rec_id, "status": "error", "error": f"validation failed: {e.errors}"})
            continue

        try:
            result = process_config(cfg)
            results.append({"recordId": rec_id, "status": "ok", "result": result})
        except Exception as e:
            results.append({"recordId": rec_id, "status": "error", "error": f"processing failed: {e}"})

    return {"results": results}
