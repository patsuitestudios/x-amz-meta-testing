# /// script
# requires-python = ">=3.11"
# dependencies = ["boto3"]
# ///
"""Test x-amz-meta-* custom metadata round-trip on AWS S3."""

import os
import sys
import uuid
import boto3

BUCKET = os.environ["S3_BUCKET"]
KEY = f"meta-test-{uuid.uuid4().hex[:8]}.txt"
METADATA = {"project": "atlas", "environment": "staging", "run-id": "42"}


def main():
    s3 = boto3.client("s3")

    print(f"PutObject s3://{BUCKET}/{KEY} with metadata: {METADATA}")
    s3.put_object(
        Bucket=BUCKET,
        Key=KEY,
        Body=b"hello",
        Metadata=METADATA,
    )

    print(f"HeadObject s3://{BUCKET}/{KEY}")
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
