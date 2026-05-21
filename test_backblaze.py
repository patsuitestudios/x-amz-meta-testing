# /// script
# requires-python = ">=3.11"
# dependencies = ["boto3"]
# ///
"""Test x-amz-meta-* custom metadata round-trip on Backblaze B2 (S3-compatible API)."""

import os
import sys
import uuid
import boto3
from botocore.config import Config

BUCKET = os.environ["B2_BUCKET"]
KEY = f"meta-test-{uuid.uuid4().hex[:8]}.txt"
METADATA = {"project": "atlas", "environment": "staging", "run-id": "42"}

B2_ENDPOINT = os.environ["B2_ENDPOINT"]


def main():
    s3 = boto3.client(
        "s3",
        endpoint_url=B2_ENDPOINT,
        config=Config(request_checksum_calculation="when_required"),
    )

    print(f"PutObject b2://{BUCKET}/{KEY} with metadata: {METADATA}")
    s3.put_object(
        Bucket=BUCKET,
        Key=KEY,
        Body=b"hello",
        Metadata=METADATA,
    )

    print(f"HeadObject b2://{BUCKET}/{KEY}")
    head = s3.head_object(Bucket=BUCKET, Key=KEY)
    returned = head.get("Metadata", {})
    print(f"Returned metadata: {returned}")

    ok = all(returned.get(k) == v for k, v in METADATA.items())
    print(f"All metadata matched: {ok}")

    print("Cleaning up...")
    s3.delete_object(Bucket=BUCKET, Key=KEY)

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
