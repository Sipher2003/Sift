"""Amazon Bedrock Llama integration."""

import json, boto3
from app.config import settings

_client = boto3.client("bedrock-runtime", region_name=settings.aws_region)

ANALYZE_PROMPT = """You are an assistant helping a recruiter screen candidates.
Use ONLY the resume text below. If something is not stated, write "not mentioned".
Do not infer or mention gender, age, ethnicity, religion, or marital status.
JOB DESCRIPTION:
{jd}
RESUME:
{resume}
Return ONLY valid JSON with exactly these keys:
{{"match_score": <integer 0-100>, "matched_skills": [<strings>],
 "missing_skills": [<strings>], "justification": "<two sentences>"}}"""
ASK_PROMPT = """Answer the recruiter's question using ONLY the resume excerpts below.
If the answer is not in the excerpts, reply "Not mentioned in the resume."
EXCERPTS:
{ctx}
QUESTION: {q}"""



def _converse(prompt: str, max_tokens: int = 500) -> str:
    resp = _client.converse(
    modelId=settings.llm_model_id,
    messages=[{"role": "user", "content": [{"text": prompt}]}],
    inferenceConfig={"maxTokens": max_tokens, "temperature": 0.2})
    return resp["output"]["message"]["content"][0]["text"]

def analyze(jd: str, resume_text: str) -> dict:
    text = _converse(ANALYZE_PROMPT.format(jd=jd, resume=resume_text[:6000]))
    try:
        return json.loads(text[text.find("{"): text.rfind("}") + 1])
    except Exception:
        return {"match_score": None, "error": "unparseable model output", "raw": text}

def answer(question: str, excerpts: list[str]) -> str:
    return _converse(ASK_PROMPT.format(ctx="\n---\n".join(excerpts), q=question), 300)

