from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

from app.ingestion.normalizer import normalize_documents
from app.ingestion.deduplication import deduplicate_documents
from app.ingestion.metadata import enrich_metadata


def load_pdf(file_path: str) -> list[Document]:
    """
    Load a PDF and return cleaned, deduplicated Documents with enriched metadata.
    Pipeline:
      1. Load pages via PyPDFLoader
      2. Normalize text (whitespace, null bytes)
      3. Deduplicate identical pages
      4. Enrich metadata (filename, path, ingestion timestamp, total pages)
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported")

    documents = PyPDFLoader(str(path)).load()
    if not documents:
        raise ValueError("No readable content found in PDF")

    documents = normalize_documents(documents)
    documents = deduplicate_documents(documents)
    documents = enrich_metadata(documents, file_path)
    return documents
