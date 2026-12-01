"""Bulk-load sample resumes."""

import pathlib
from app.services.pipeline import ingest_pdf


for p in sorted(pathlib.Path("../data/sample_resumes").glob("*.pdf")):
    try:
        print(p.name, ingest_pdf(p.name, p.read_bytes()))
    except Exception as e:
        print("FAILED", p.name, e)