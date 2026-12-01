# Sift

Sift is an in-progress AI resume search project for recruiters and hiring managers. It uses retrieval-augmented generation (RAG) to find resumes that are semantically relevant to a job description, then uses a large language model to assess the shortlisted candidates.

The project is intended to support human decisions, not make automated hiring decisions.

## Project Status

This repository is currently in the development stage.

### Present in the repository

- Python/FastAPI project structure
- PDF text extraction service
- Character-based, overlapping text chunking
- Amazon Bedrock embedding integration
- Amazon S3 upload integration
- PostgreSQL and pgvector schema
- PostgreSQL connection and vector search helpers
- Resume ingestion orchestration
- Database connection test script
- React/Vite frontend scaffold

### Still in progress

- FastAPI route implementation
- Candidate ranking implementation
- Bedrock LLM analysis and follow-up answers
- React user interface
- Bulk ingestion script validation
- Automated retrieval and grounding evaluation
- Security controls and deployment

## Problem

Recruiters often need to search hundreds of resumes for a role. Exact keyword search is insufficient because a resume may describe the same capability with different words. For example, "REST services in Flask" can satisfy a requirement for "API development experience."

Sift narrows the candidate pool by meaning, rather than reading every resume in a single language model prompt.

## Core Features

The planned application provides:

- Batch PDF resume ingestion
- Resume text extraction and chunking
- Semantic embedding storage with pgvector
- Vector retrieval for a pasted job description
- Ranked candidate shortlisting
- Matched skills, missing skills, and a grounded justification
- Candidate-specific follow-up questions
- A React interface for upload and search

## Why RAG

A single resume and one job description can fit in a prompt. Hundreds of resumes cannot be compared consistently or economically in one prompt.

Sift reduces the problem to two stages:

1. Retrieval selects relevant resume chunks using vector similarity.
2. The language model analyzes only the retrieved or shortlisted resume text and returns structured evidence.

## System Architecture

```mermaid
flowchart LR
    Recruiter[Recruiter]
    UI[React and Vite]
    API[FastAPI]

    subgraph Ingest["Resume ingestion"]
        PDF[Resume PDF]
        S3[(Amazon S3)]
        Extract[PDF text extraction]
        Chunk[Overlapping chunks]
    end

    subgraph Retrieval["Search and analysis"]
        Query[Job description]
        EmbedJD[Embed text]
        VectorSearch[pgvector search]
        Ranking[Candidate ranking]
        LLM[Amazon Bedrock Llama]
        Result[Ranked shortlist]
    end

    DB[(PostgreSQL with pgvector)]

    Recruiter -->|Upload resumes| UI
    UI -->|Multipart upload| API
    API -->|Store raw PDF| S3
    API --> PDF
    PDF --> Extract
    Extract --> Chunk
    Chunk -->|Each chunk| Titan[Amazon Bedrock Titan Embeddings]
    Titan -->|1024-dimensional vector| DB
    Chunk -->|Chunk text| DB

    Recruiter -->|Paste job description| UI
    UI -->|Search request| API
    Query --> API
    API --> EmbedJD
    EmbedJD -->|Titan embedding| VectorSearch
    VectorSearch <-->|Cosine similarity| DB
    VectorSearch --> Ranking
    Ranking -->|Top candidates| LLM
    LLM -->|Structured JSON| Result
    Result --> API
    API -->|Candidate results| UI

    Recruiter -->|Follow-up question| UI
    UI -->|Ask request| API
    API -->|Retrieve for one resume| VectorSearch
    VectorSearch -->|Relevant excerpts| LLM
```

## Data Flow

### Resume ingestion

1. A PDF is uploaded through the API.
2. The raw file is stored in Amazon S3.
3. `pdfplumber` extracts text from the PDF pages.
4. Text is split into overlapping chunks of approximately 1,200 characters with a 200-character overlap.
5. Amazon Bedrock Titan Text Embeddings V2 converts each chunk into a 1,024-dimensional vector.
6. PostgreSQL stores the resume, chunk text, chunk index, S3 key, and embedding.

### Job description search

1. The job description is embedded with the same embedding model used for resumes.
2. pgvector finds the closest resume chunks using cosine distance.
3. Chunk results are grouped by resume.
4. A resume is ranked using the average similarity of its top three matching chunks.
5. The highest-ranked resumes are sent to the language model for structured analysis.

### Follow-up questions

1. The question is embedded.
2. The system searches chunks belonging only to the selected resume.
3. The Bedrock model answers using only the retrieved excerpts.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI, Uvicorn |
| PDF extraction | pdfplumber |
| Raw file storage | Amazon S3 |
| Embeddings | Amazon Bedrock Titan Text Embeddings V2 |
| Language model | Amazon Bedrock Llama 3.1 |
| Vector database | PostgreSQL with pgvector |
| Database development hosts | Supabase or Neon |
| AWS SDK | boto3 |
| Configuration | Pydantic Settings |

## Repository Structure

```text
Sift/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py
│   │   ├── services/
│   │   │   ├── extract.py
│   │   │   ├── chunk.py
│   │   │   ├── embed.py
│   │   │   ├── store.py
│   │   │   ├── ranking.py
│   │   │   ├── llm.py
│   │   │   └── pipeline.py
│   │   ├── config.py
│   │   └── main.py
│   ├── db/
│   │   └── schema.sql
│   ├── scripts/
│   │   └── ingest_samples.py
│   ├── requirements.txt
│   └── test_db.py
├── frontend/
│   └── src/
├── data/
│   └── sample_resumes/
└── README.md
```

## Database Schema

The database contains two main tables.

### `resumes`

Stores resume metadata and the complete extracted text:

- `id`
- `filename`
- `s3_key`
- `full_text`
- `uploaded_at`

### `chunks`

Stores searchable sections of a resume:

- `id`
- `resume_id`
- `chunk_index`
- `content`
- `embedding`

The `embedding` column is a pgvector `VECTOR(1024)` field. The 1,024 dimensions match the configured Titan Text Embeddings V2 output.

The schema uses the pgvector cosine operator:

```sql
embedding <=> query_vector
```

This operator returns cosine distance. Similarity is calculated as `1 - distance`.

## Local Setup

### Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer
- Git
- AWS account and configured Bedrock access
- PostgreSQL database with pgvector enabled
- AWS S3 bucket

### Backend

From the repository root:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `backend/.env`:

```env
AWS_REGION=ap-south-1
S3_BUCKET=your-bucket-name
DATABASE_URL=postgresql://user:password@host:5432/postgres
EMBED_MODEL_ID=amazon.titan-embed-text-v2:0
LLM_MODEL_ID=meta.llama3-1-8b-instruct-v1:0
```

Create the database objects:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Then run the statements in [backend/db/schema.sql](/D:/GitHub/Sift/backend/db/schema.sql).

Verify the database connection:

```powershell
python test_db.py
```

Start the API when route implementation is complete:

```powershell
uvicorn app.main:app --reload
```

The API documentation will then be available at `http://localhost:8000/docs`.

### Frontend

In a separate terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

Start the development server:

```powershell
npm run dev
```

The frontend development URL is typically `http://localhost:5173`.

## Planned API

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/resumes` | Upload one PDF resume |
| `GET` | `/resumes` | List stored resumes |
| `POST` | `/search` | Search resumes using a job description |
| `POST` | `/ask` | Ask a question about one resume |
| `GET` | `/health` | Check API health |

Example search request:

```json
{
  "job_description": "Backend engineer with Python, REST APIs and AWS experience.",
  "top_k": 10
}
```

Planned search response fields:

- `resume_id`
- `filename`
- `similarity`
- `match_score`
- `matched_skills`
- `missing_skills`
- `justification`


## Evaluation

The quality of the system should be measured with synthetic or consented resume data.

| Metric | Method |
|---|---|
| Precision at K | Expected relevant resumes found in the top K |
| Retrieval coverage | Relevant candidates found in the top 5 or top 10 |
| Match-score sanity | Stronger matches receive stronger relative scores |
| Grounding | Matched skills appear in the resume text |
| Hallucination rate | Invented skills found in a sample review |
| Latency | Time required to complete `/search` |
| Fairness | Same score for equivalent resumes differing only in name |

Chunk size, overlap, retrieval count, ranking logic, prompt structure, and shortlist size should be changed one at a time and measured against the same test set.

## Responsible AI

Resume screening can reproduce or amplify bias. Sift must be treated as decision support.

- Recruiters make the final hiring decision.
- Resume evidence should be visible alongside model output.
- The model must not infer protected characteristics.
- Development should use synthetic or properly consented resumes.
- Real resumes must not be committed to Git.
- Equivalent resumes should be tested for unfair score differences.
- Names or PII should be masked before broader deployment.
- Match scores should be treated as relative signals, not exact qualifications.

## Security and Cost Considerations

- Never commit `.env`, AWS credentials, database credentials, or uploaded resumes.
- Use a least-privilege IAM user.
- Keep S3 public access disabled.
- Restrict deployed database access to required clients.
- Use a shared API key or authentication before exposing the API publicly.
- Set a low AWS billing alert budget.
- Delete temporary RDS resources after demos.
- Deactivate or remove project AWS keys when they are no longer needed.
- Verify current AWS model availability, model IDs, and regional pricing before deployment.

## Future Improvements

- Section-aware resume chunking
- OCR or Amazon Textract for scanned PDFs
- Hybrid keyword and vector search
- Candidate metadata filtering
- PII masking and Bedrock Guardrails
- Retrieval caching
- Automated evaluation harness
- Audit logging
- RDS deployment
- Lambda and API Gateway deployment
- Authentication and role-based access

## License

See [LICENSE](/D:/GitHub/Sift/LICENSE).

