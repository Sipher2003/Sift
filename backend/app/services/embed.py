"""Embedding service for resume chunks."""

import json, boto3
from app.config import settings

_client = boto3.client("bedrock-runtime", region_name=settings.aws_region)

def embed_text(text: str) -> list[float]:
    body = json.dumps({"inputText": text, "dimensions": 1024, "normalize": True})
    resp = _client.invoke_model(modelId=settings.embed_model_id, body=body,contentType="application/json", accept="application/json")
    return json.loads(resp["body"].read())["embedding"]



