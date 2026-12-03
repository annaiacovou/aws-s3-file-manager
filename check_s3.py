"""Check that this instance can reach the S3 bucket.

Usage: venv/bin/python check_s3.py BUCKET_NAME
"""
import sys

import boto3

if len(sys.argv) != 2:
    sys.exit("Usage: venv/bin/python check_s3.py BUCKET_NAME")

bucket = sys.argv[1]
s3 = boto3.client("s3", region_name="ap-southeast-2")
try:
    count = s3.list_objects_v2(Bucket=bucket).get("KeyCount", 0)
except Exception as e:
    sys.exit(f"FAILED: {e}")
print(f"OK: the instance can read bucket {bucket} ({count} files in it).")
