import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.ingestion.pipeline import ingest_document
from app.retrieval.vector_search import retrieve_documents
from app.retrieval.bm25 import bm25_search

# ── Ingest ────────────────────────────────────────────────────────────────────
print("=" * 60)
print("INGESTION PIPELINE")
print("=" * 60)

summary = ingest_document(
    file_path="uploads/sample_enterprise_rag_document.pdf",
    tenant_id="company_001",
    document_id="KB-OPS-001",
)
print("\nSummary:", summary)

# ── Retrieval ─────────────────────────────────────────────────────────────────
query = "How often are employee access reviews conducted?"

print("\n" + "=" * 60)
print("VECTOR SEARCH (ANN)")
print("=" * 60)
vector_results = retrieve_documents(query=query, tenant_id="company_001", k=3)
for i, (doc, score) in enumerate(vector_results, 1):
    print(f"\nResult {i} | score: {score:.4f}")
    print("Content:", doc.page_content[:200])
    print("chunk_index:", doc.metadata.get("chunk_index"),
          "| char_count:", doc.metadata.get("char_count"),
          "| chunk_hash:", doc.metadata.get("chunk_hash"))

print("\n" + "=" * 60)
print("BM25 KEYWORD SEARCH")
print("=" * 60)
bm25_results = bm25_search(query=query, tenant_id="company_001", k=3)
for i, doc in enumerate(bm25_results, 1):
    print(f"\nResult {i}")
    print("Content:", doc.page_content[:200])
    print("chunk_index:", doc.metadata.get("chunk_index"),
          "| char_count:", doc.metadata.get("char_count"))

from app.retrieval.hybrid_search import hybrid_search

print("\n" + "=" * 60)
print("HYBRID SEARCH + RERANKING (Top-K)")
print("=" * 60)
top_k = hybrid_search(query=query, tenant_id="company_001", k=4)
for i, doc in enumerate(top_k, 1):
    print(f"\nRank {i} | chunk_index={doc.metadata.get('chunk_index')} | char_count={doc.metadata.get('char_count')}")
    print("Content:", doc.page_content[:200])
