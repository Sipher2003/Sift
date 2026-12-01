"""Postgres and pgvector storage access."""

import numpy as np, psycopg
from pgvector.psycopg import register_vector
from app.config import settings


def get_conn():
    conn = psycopg.connect(settings.database_url, prepare_threshold=None)
    register_vector(conn)
    return conn


def save_resume(filename, s3_key, full_text, chunks, embeddings) -> int:
    with get_conn() as conn:
        rid = conn.execute("INSERT INTO resumes (filename, s3_key, full_text) VALUES (%s,%s,%s) RETURNING id",(filename, s3_key, full_text)).fetchone()[0]
    with conn.cursor() as cur:
        cur.executemany("INSERT INTO chunks (resume_id, chunk_index, content, embedding) VALUES (%s,%s,%s,%s)",[(rid, i, c, np.array(e)) for i, (c, e) in enumerate(zip(chunks, embeddings))])
    return rid



def search_chunks(query_vec, limit=50, resume_id=None):
    q = np.array(query_vec)
    sql = "SELECT resume_id, content, 1 - (embedding <=> %s) AS score FROM chunks"
    params = [q]
    if resume_id is not None:
        sql += " WHERE resume_id = %s"
        params.append(resume_id)
        sql += " ORDER BY embedding <=> %s LIMIT %s"
        params += [q, limit]
        with get_conn() as conn:
            return conn.execute(sql, params).fetchall()
        
        

def get_resume(rid: int) -> dict:
    with get_conn() as conn:
        r = conn.execute("SELECT id, filename, full_text FROM resumes WHERE id=%s", (rid,)).fetchone()
    return {"id": r[0], "filename": r[1], "full_text": r[2]}



def list_resumes() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT id, filename, uploaded_at FROM resumes ORDER BY id").fetchall()
    return [{"id": r[0], "filename": r[1], "uploaded_at": str(r[2])} for r in rows]