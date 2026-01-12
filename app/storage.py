import uuid

import boto3
from botocore.exceptions import ClientError

BUCKET_NAME = "filesvc-bucket"

s3_client = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id="minioadmin",
    aws_secret_access_key="minioadmin",
    region_name="us-east-1",
)


def ensure_bucket_exists() -> None:
    try:
        s3_client.head_bucket(Bucket=BUCKET_NAME)
    except ClientError:
        s3_client.create_bucket(Bucket=BUCKET_NAME)


def generate_object_key(username: str, filename: str) -> str:
    unique_id = uuid.uuid4().hex
    return f"{username}/{unique_id}_{filename}"


def upload_fileobj(fileobj, object_key: str) -> None:
    s3_client.upload_fileobj(fileobj, BUCKET_NAME, object_key)


def list_user_objects(username: str):
    prefix = f"{username}/"
    try:
        response = s3_client.list_objects_v2(Bucket=BUCKET_NAME, Prefix=prefix)
    except ClientError:
        return []
    contents = response.get("Contents", [])
    return contents