import logging
import threading
from io import BytesIO
from typing import BinaryIO

import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from app.config import config

logger = logging.getLogger(__name__)


class S3:
    def __init__(self):
        self._access_key = config.S3_ACCESS_KEY
        self._access_secret = config.S3_ACCESS_SECRET
        self.bucket_name = config.S3_BUCKET_NAME
        self.region = config.S3_REGION

        self.session = self.create_session()

    def create_session(self):
        return boto3.Session(
            aws_access_key_id=self._access_key,
            aws_secret_access_key=self._access_secret,
            region_name=self.region,
        )

    async def create_dir(self, path: str):
        async with self.session.resource("s3") as s3:
            bucket = await s3.Bucket(self.bucket_name)
            await bucket.put_object(Body='', Key=path)

    async def upload(self, files: list[BinaryIO], paths: list[str]):
        """
        Uploading to S3 Bucket.
        """
        if len(files) != len(paths):
            raise ValueError("Invalid Input: The number of files and paths do not match.")

        threads = []
        for file, path in zip(files, paths):
            th = threading.Thread(
                target=self.upload_single_file,
                args=(
                    file,
                    path,
                ),
            )
            th.start()
            threads.append(th)

        for index, thread in enumerate(threads):
            thread.join()

    def upload_single_file(self, file: BinaryIO, path):
        client = self.create_session().client("s3", region_name=self.region)
        try:
            client.upload_fileobj(file, self.bucket_name, path)
        except NoCredentialsError:
            logger.error("AWS Credentials not available!")
        except Exception as e:
            logger.error("Failed to upload file to S3: %s", e)
            raise e

    async def download_single_file(self, path: str) -> BytesIO | None:
        async with self.session.client("s3") as s3:
            buffer = BytesIO()
            file_name = path.split("/")[-1]
            try:
                await s3.download_fileobj(self.bucket_name, path, buffer)
                buffer.name = file_name
            except ClientError as e:
                logger.error("Failed to download file from S3: %s", e)
                return None
            return buffer


s3 = S3()
