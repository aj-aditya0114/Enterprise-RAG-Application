import hashlib
from pathlib import Path
from datetime import datetime, timezone
from langchain_core.documents import Document


def enrich_metadata(documents: list[Document], file_path: str) -> list[Document]:
    """
    Attach consistent metadata to every Document:
      - file_name   : base filename
      - file_path   : full path as given
      - ingested_at : UTC ISO-8601 timestamp
      - total_pages : total page count for this file
    Existing metadata fields (e.g. 'page', 'source') are preserved.
    """
    total_pages = len(documents)
    file_name = Path(file_path).name
    ingested_at = datetime.now(timezone.utc).isoformat()

    for doc in documents:
        doc.metadata.setdefault("source", file_path)
        doc.metadata["file_name"] = file_name
        doc.metadata["file_path"] = file_path
        doc.metadata["ingested_at"] = ingested_at
        doc.metadata["total_pages"] = total_pages

    return documents


def enrich_chunks(chunks: list[Document]) -> list[Document]:
    """
    Map chunk-level metadata onto every chunk after splitting:
      - chunk_index : position within this document (0-based)
      - chunk_total : total number of chunks produced
      - char_count  : character length of this chunk's content
      - chunk_hash  : MD5 of content (useful for chunk-level dedup / change detection)
    All page-level metadata inherited from the loader is preserved.
    """
    total = len(chunks)
    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = index
        chunk.metadata["chunk_total"] = total
        chunk.metadata["char_count"] = len(chunk.page_content)
        chunk.metadata["chunk_hash"] = hashlib.md5(
            chunk.page_content.encode()
        ).hexdigest()
    return chunks
