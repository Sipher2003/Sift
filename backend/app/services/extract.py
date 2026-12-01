"""PDF-to-text extraction service."""

import io, pdfplumber


def extract_text(file_bytes:bytes)-> str:
    pages=[]
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()

