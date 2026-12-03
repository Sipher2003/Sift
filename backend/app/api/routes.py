"""API routes for resumes, search, and asking questions."""

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.services import store, llm
from app.services.embed import embed_text
from app.services.pipeline import ingest_pdf
from app.services.ranking import top_resumes


router = APIRouter()

class SearchRequest(BaseModel):
    job_description: str
    top_k: int = 10


class AskRequest(BaseModel):
    resume_id: int
    question: str


@router.post("/resumes")
def upload_resume(file: UploadFile = File(...)):
 if not file.filename.lower().endswith(".pdf"):
    raise HTTPException(400, "Only PDF files are supported")
 try:
    return ingest_pdf(file.filename, file.file.read())
 except ValueError as e:
    raise HTTPException(422, str(e))


@router.get("/resumes")
def list_resumes():
    return store.list_resumes()


@router.post("/search")
def search(req: SearchRequest):
    rows = store.search_chunks(embed_text(req.job_description), limit=50)
    results = []
    for rid, sim in top_resumes(rows, req.top_k):
        r = store.get_resume(rid)
        analysis = llm.analyze(req.job_description, r["full_text"])
        results.append({"resume_id": rid, "filename": r["filename"],"similarity": round(sim, 3), **analysis})
        results.sort(key=lambda x: x.get("match_score") or 0, reverse=True)
    return results


@router.post("/ask")
def ask(req: AskRequest):
    rows = store.search_chunks(embed_text(req.question), limit=4, resume_id=req.resume_id)
    excerpts = [r[1] for r in rows]
    return {"answer": llm.answer(req.question, excerpts), "sources": excerpts}

