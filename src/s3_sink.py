from pathlib import Path
from typing import Optional

import boto3


class S3RawEventSink:
    

    def __init__(self, bucket_name: str, region_name: str, key_prefix: str = "raw/events/") -> None:
        if not bucket_name:
            raise ValueError("S3 bucket name is required")

        self.bucket_name = bucket_name
        self.region_name = region_name
        self.key_prefix = key_prefix.rstrip("/") + "/"
        self.client = boto3.client("s3", region_name=self.region_name)

    def upload_file(self, local_file_path: Path, object_name: Optional[str] = None) -> str:
        
        if object_name is None:
            object_name = local_file_path.name

        s3_key = f"{self.key_prefix}{object_name}"

        self.client.upload_file(
            Filename=str(local_file_path),
            Bucket=self.bucket_name,
            Key=s3_key,
        )

        return s3_key