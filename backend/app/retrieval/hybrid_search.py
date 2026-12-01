"""
Retrieval pipeline:
  User Query -> Query Processing -> Query Embedding
      -> Hybrid Retrieval (BM25 + Vector)
      -> Result Fusion (RRF)
      -> Reranking (cross-encoder)
      -> Top-K Documents
"""
import re
from langchain_core.documents import Document

from app.ingestion.embedding import get_embedding_model
from app.retrieval.vector_search import retrieve_documents
from app.retrieval.bm25 import bm25_search
from app.retrieval.reranker import rerank
from app.rag.confidence import score_documents


# ── 1. Query Processing ───────────────────────────────────────────────────────

def process_query(query: str) -> str:
    query = query.replace("\x00", "")
    query = re.sub(r"\s+", " ", query).strip()
    if not query:
        raise ValueError("Query is empty after processing")
    return query


# ── 2. Query Embedding ────────────────────────────────────────────────────────

def embed_query(query: str) -> list[float]:
    return get_embedding_model().embed_query(query)


# ── 3. Result Fusion — Reciprocal Rank Fusion (RRF) ──────────────────────────

def _rrf_merge(
    vector_results: list[tuple[Document, float]],
    bm25_results: list[Document],
    k_rrf: int = 60,
) -> list[Document]:
    """
    Combine two ranked lists into one using RRF.
    RRF score = sum(1 / (k_rrf + rank)) across lists.
    Deduplication is by chunk_hash when available, otherwise page_content.
    """
    scores: dict[str, float] = {}
    docs: dict[str, Document] = {}

    def key(doc: Document) -> str:
        return doc.metadata.get("chunk_hash") or doc.page_content

    for rank, (doc, _) in enumerate(vector_results, start=1):
        k = key(doc)
        scores[k] = scores.get(k, 0.0) + 1.0 / (k_rrf + rank)
        docs[k] = doc

    for rank, doc in enumerate(bm25_results, start=1):
        k = key(doc)
        scores[k] = scores.get(k, 0.0) + 1.0 / (k_rrf + rank)
        docs[k] = doc

    return [docs[k] for k in sorted(scores, key=lambda k: scores[k], reverse=True)]


# ── 4. Full Pipeline ──────────────────────────────────────────────────────────

def hybrid_search(
    query: str,
    tenant_id: str,
    k: int = 4,
    fetch_k: int = 10,
) -> list[Document]:
    """
    Full retrieval pipeline returning top-k reranked Documents.

    fetch_k: how many candidates to pull from each index before fusion/reranking.
             More candidates = better recall at the cost of reranking time.
    """
    # Step 1 — process
    clean_query = process_query(query)

    # Step 2 — embed (validates model; vector_search uses it internally)
    embed_query(clean_query)

    # Step 3 — retrieve from both indexes
    vector_results = retrieve_documents(query=clean_query, tenant_id=tenant_id, k=fetch_k)
    bm25_results = bm25_search(query=clean_query, tenant_id=tenant_id, k=fetch_k)

    # Step 4 — fuse with RRF
    fused = _rrf_merge(vector_results, bm25_results)

    # Step 5 — rerank
    top_k = rerank(query=clean_query, documents=fused, top_k=k)

    # Step 6 — source confidence scoring
    return score_documents(query=clean_query, documents=top_k)
