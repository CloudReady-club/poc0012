try:
    import boto3
except Exception:
    boto3 = None


class S3Client:
    def __init__(self, boto3_session=None):
        self._session = boto3_session
        self._s3 = None

    def _client(self):
        if self._s3 is None:
            if boto3 is None:
                raise RuntimeError("boto3 is required for real S3 access")
            self._s3 = boto3.client("s3")
        return self._s3

    def get_object_bytes(self, bucket: str, key: str) -> bytes:
        client = self._client()
        resp = client.get_object(Bucket=bucket, Key=key)
        return resp["Body"].read()
