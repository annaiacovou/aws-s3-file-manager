"""A small web app that manages files in an S3 bucket.

It runs on an EC2 instance. AWS credentials come from the instance's IAM role,
so there are no access keys anywhere in this code.
"""
import os

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

BUCKET = os.environ["BUCKET_NAME"]
REGION = os.environ.get("AWS_REGION", "ap-southeast-2")

s3 = boto3.client("s3", region_name=REGION, config=Config(signature_version="s3v4"))

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB upload limit


@app.get("/")
def index():
    files = []
    paginator = s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=BUCKET):
        files.extend(page.get("Contents", []))
    files.sort(key=lambda f: f["LastModified"], reverse=True)
    return render_template("index.html", files=files, bucket=BUCKET)


@app.post("/upload")
def upload():
    file = request.files.get("file")
    name = secure_filename(file.filename) if file else ""
    if not name:
        flash("Choose a file first.")
        return redirect(url_for("index"))
    s3.upload_fileobj(file, BUCKET, name)
    flash(f"Uploaded {name}.")
    return redirect(url_for("index"))


@app.get("/download/<path:key>")
def download(key):
    # A presigned URL lets the browser download straight from S3 for 5 minutes,
    # even though the bucket itself stays private.
    try:
        s3.head_object(Bucket=BUCKET, Key=key)
    except ClientError:
        abort(404)
    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET, "Key": key,
                "ResponseContentDisposition": f'attachment; filename="{key}"'},
        ExpiresIn=300,
    )
    return redirect(url)


@app.post("/delete/<path:key>")
def delete(key):
    s3.delete_object(Bucket=BUCKET, Key=key)
    flash(f"Deleted {key}.")
    return redirect(url_for("index"))


@app.errorhandler(413)
def too_large(_):
    flash("That file is over the 20 MB limit.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
