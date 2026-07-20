"""Client S3 pointant vers LocalStack (équivalent local du bucket S3 d'un vrai compte AWS)."""
import os
import boto3

ENDPOINT_URL = os.environ.get("LOCALSTACK_ENDPOINT", "http://localhost:4566")
BUCKET = os.environ.get("BUCKET", "mon-bucket")


def s3_client():
    return boto3.client(
        "s3",
        endpoint_url=ENDPOINT_URL,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1",
    )
