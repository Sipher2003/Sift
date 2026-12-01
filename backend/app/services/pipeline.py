"""Resume ingestion orchestration."""

from uuid import uuid4
import boto3
from app.config import settings
from app.services import store
from app.services.extract import extract_text
from app.services.chunk import chunk_text
from app.services.embed import embed_text

_s3 = boto3.client("s3", region_name=settings.aws_region)

def ingest_pdf(filename: str, data: bytes) -> dict:
    text = extract_text(data)
    if not text:
        raise ValueError("No extractable text (scanned PDF?)")
    key = f"resumes/{uuid4()}_{filename}"
    _s3.put_object(Bucket=settings.s3_bucket, Key=key, Body=data)
    chunks = chunk_text(text)
    embeddings = [embed_text(c) for c in chunks]
    rid = store.save_resume(filename, key, text, chunks, embeddings)
    return {"id": rid, "chunks": len(chunks)}


