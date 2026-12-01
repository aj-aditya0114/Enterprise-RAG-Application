"""
Source confidence scoring for retrieved documents.

Three signals combined into a 0-1 confidence score:
  - Freshness : how recently the document was ingested
  - Trust     : source file heuristic (pdf > unknown)
  - Overlap   : fraction of query tokens found in the chunk text

The final score and each component are written into doc.metadata so
downstream code (generation, citations) can use them directly.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from langchain_core.documents import Document


# ── Signal functions (each returns 0.0 – 1.0) ────────────────────────────────

def _freshness_score(doc: Document, now: datetime) -> float:
    """
    1.0 for documents ingested today, decaying to 0.0 after 365 days.
    Falls back to 0.5 when ingested_at is missing.
    """
    ingested_at = doc.metadata.get("ingested_at")
    if not ingested_at:
        return 0.5
    try:
        ingested = datetime.fromisoformat(ingested_at)
        age_days = (now - ingested).days
        return max(0.0, 1.0 - age_days / 365)
    except (ValueError, TypeError):
        return 0.5


def _trust_score(doc: Document) -> float:
    """
    Simple heuristic based on file extension.
    pdf → 1.0 | txt → 0.8 | unknown → 0.6
    """
    file_name = doc.metadata.get("file_name", "")
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    return {"pdf": 1.0, "txt": 0.8}.get(ext, 0.6)


def _overlap_score(query: str, doc: Document) -> float:
    """
    Fraction of unique query tokens that appear in the chunk text.
    Case-insensitive word match.
    """
    query_tokens = set(re.findall(r"\w+", query.lower()))
    if not query_tokens:
        return 0.0
    text = doc.page_content.lower()
    matched = sum(1 for t in query_tokens if t in text)
    return matched / len(query_tokens)


# ── Public API ────────────────────────────────────────────────────────────────

def score_documents(
    query: str,
    documents: list[Document],
    w_freshness: float = 0.2,
    w_trust: float = 0.3,
    w_overlap: float = 0.5,
) -> list[Document]:
    """
    Compute a confidence score for each document and write it back into metadata.

    Adds to doc.metadata:
      - confidence       : weighted composite score (0-1)
      - score_freshness  : freshness component
      - score_trust      : trust component
      - score_overlap    : overlap component

    Documents are returned sorted by confidence descending.
    """
    now = datetime.now(timezone.utc)

    for doc in documents:
        freshness = _freshness_score(doc, now)
        trust = _trust_score(doc)
        overlap = _overlap_score(query, doc)

        confidence = (
            w_freshness * freshness
            + w_trust * trust
            + w_overlap * overlap
        )

        doc.metadata["confidence"] = round(confidence, 4)
        doc.metadata["score_freshness"] = round(freshness, 4)
        doc.metadata["score_trust"] = round(trust, 4)
        doc.metadata["score_overlap"] = round(overlap, 4)

    return sorted(documents, key=lambda d: d.metadata["confidence"], reverse=True)
