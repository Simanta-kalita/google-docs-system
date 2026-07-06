# import boto3
import json
from typing import Optional

# Mock S3 Bucket for local development
_mock_s3_bucket = {}

class S3Repository:
    def __init__(self):
        # In production:
        # self.s3 = boto3.client('s3', region_name='us-east-1')
        # self.bucket_name = "google-docs-clone-blobs"
        pass

    async def get_document(self, document_id: str) -> Optional[str]:
        # Production:
        # response = self.s3.get_object(Bucket=self.bucket_name, Key=document_id)
        # return response['Body'].read().decode('utf-8')
        
        return _mock_s3_bucket.get(document_id)

    async def save_document(self, document_id: str, content: str) -> bool:
        # Production:
        # self.s3.put_object(Bucket=self.bucket_name, Key=document_id, Body=content.encode('utf-8'))
        
        _mock_s3_bucket[document_id] = content
        return True

s3_repo = S3Repository()