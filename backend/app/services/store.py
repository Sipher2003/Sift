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


# Corrected full version below.
# These later function definitions replace the earlier definitions when Python
# loads this file. The original code above is preserved .

# Imports used by this corrected version.
# import numpy as np
# import psycopg
# from pgvector.psycopg import register_vector
# from app.config import settings


# # Open a PostgreSQL connection and teach psycopg how to handle pgvector values.
# def get_conn():
#     conn = psycopg.connect(settings.database_url, prepare_threshold=None)
#     register_vector(conn)
#     return conn


# # Save the resume record and all its chunks using the same open connection.
# # If an insert fails, the connection context rolls back the transaction.
# def save_resume(filename, s3_key, full_text, chunks, embeddings) -> int:
#     with get_conn() as conn:
#         # First save the resume and get its database-generated ID.
#         rid = conn.execute(
#             "INSERT INTO resumes (filename, s3_key, full_text) "
#             "VALUES (%s, %s, %s) RETURNING id",
#             (filename, s3_key, full_text),
#         ).fetchone()[0]

#         # Link each chunk to that resume ID and save its embedding vector.
#         with conn.cursor() as cur:
#             cur.executemany(
#                 "INSERT INTO chunks "
#                 "(resume_id, chunk_index, content, embedding) "
#                 "VALUES (%s, %s, %s, %s)",
#                 [
#                     (rid, index, content, np.array(embedding))
#                     for index, (content, embedding) in enumerate(
#                         zip(chunks, embeddings)
#                     )
#                 ],
#             )

#     return rid


# # Find the closest text chunks to a query vector.
# # If resume_id is given, search only that resume; otherwise search all resumes.
# def search_chunks(query_vec, limit=50, resume_id=None):
#     query = np.array(query_vec)
#     sql = (
#         "SELECT resume_id, content, "
#         "1 - (embedding <=> %s) AS score "
#         "FROM chunks"
#     )
#     params = [query]

#     # This filter is used for questions about one selected resume.
#     if resume_id is not None:
#         sql += " WHERE resume_id = %s"
#         params.append(resume_id)

#     # Always order and limit results, including searches across all resumes.
#     sql += " ORDER BY embedding <=> %s LIMIT %s"
#     params.extend([query, limit])

#     with get_conn() as conn:
#         return conn.execute(sql, params).fetchall()


# # Get one resume's identifying information and full extracted text.
# def get_resume(rid: int) -> dict:
#     with get_conn() as conn:
#         row = conn.execute(
#             "SELECT id, filename, full_text FROM resumes WHERE id = %s",
#             (rid,),
#         ).fetchone()

#     if row is None:
#         raise LookupError(f"Resume with id {rid} was not found")

#     return {"id": row[0], "filename": row[1], "full_text": row[2]}


# # List resume names and upload times for display in the application.
# def list_resumes() -> list[dict]:
#     with get_conn() as conn:
#         rows = conn.execute(
#             "SELECT id, filename, uploaded_at FROM resumes ORDER BY id"
#         ).fetchall()

#     return [
#         {"id": row[0], "filename": row[1], "uploaded_at": str(row[2])}
#         for row in rows
#     ]