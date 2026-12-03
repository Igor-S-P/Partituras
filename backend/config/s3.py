import os
import boto3
from botocore.client import Config
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=env_path)

def get_s3_client():
    endpoint_url=os.getenv("S3_ENDPOINT_URL") or None
    
    session = boto3.Session(
        aws_access_key_id=os.getenv("RUSTFS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("RUSTFS_SECRET_ACCESS_KEY"),
        region_name=os.getenv("RUSTFS_REGION"),
    )

    return session.client(
        "s3",
        endpoint_url=endpoint_url,
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
        ),
    )