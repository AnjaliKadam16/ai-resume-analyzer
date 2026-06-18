"""Extract plain text from PDF and DOCX resume files."""

from io import BytesIO

from PyPDF2 import PdfReader
from docx import Document


def extract_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def extract_from_docx(file_bytes: bytes) -> str:
    doc = Document(BytesIO(file_bytes))
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip()).strip()


def extract_text(filename: str, file_bytes: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        return extract_from_pdf(file_bytes)
    if name.endswith(".docx"):
        return extract_from_docx(file_bytes)
    raise ValueError("Unsupported file type. Please upload a PDF or DOCX file.")
