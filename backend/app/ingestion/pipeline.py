"""
Ingestion pipeline — single entry point to ingest a document into the knowledge base.

Flow:
  load_pdf → normalize → deduplicate → enrich metadata
      → split → enrich chunks
      → generate embeddings
      → [Vector DB (Qdrant/ANN index)]  +  [BM25 keyword index]
      → Knowledge Base ready
"""
from app.ingestion.loader import load_pdf
from app.ingestion.chunker import split_documents
from app.ingestion.metadata import enrich_chunks
from app.ingestion.embedding import generate_embeddings
from app.retrieval.vector_search import store_documents, create_collection
from app.retrieval.bm25 import build_bm25_index


def ingest_document(
    file_path: str,
    tenant_id: str,
    document_id: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> dict:
    """
    Full ingestion pipeline for a single PDF.
    Returns a summary dict with counts for each stage.
    """
    # 1. Load + normalize + deduplicate + enrich page metadata
    documents = load_pdf(file_path)
    print(f"[1] Pages loaded: {len(documents)}")

    # 2. Chunk
    chunks = split_documents(documents, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    print(f"[2] Chunks produced: {len(chunks)}")

    # 3. Enrich chunks with chunk-level metadata
    chunks = enrich_chunks(chunks)
    print(f"[3] Chunk metadata enriched")

    # 4. Stamp tenant + document ID (needed before both indexes)
    for chunk in chunks:
        chunk.metadata["tenant_id"] = tenant_id
        chunk.metadata["document_id"] = document_id

    # 5. Generate embeddings (validates model + returns vectors)
    vectors = generate_embeddings(chunks)
    print(f"[4] Embeddings generated: {len(vectors)} vectors of dim {len(vectors[0])}")

    # 6a. Vector DB → ANN index (Qdrant)
    create_collection()
    from langchain_qdrant import QdrantVectorStore
    from app.retrieval.vector_search import client, get_vector_store
    vector_store = get_vector_store()
    vector_store.add_documents(documents=chunks)
    print(f"[5a] Stored {len(chunks)} chunks in Qdrant (ANN index)")

    # 6b. BM25 → keyword index (persisted to disk)
    build_bm25_index(chunks)
    print(f"[5b] BM25 keyword index built and persisted")

    return {
        "pages": len(documents),
        "chunks": len(chunks),
        "vectors": len(vectors),
        "tenant_id": tenant_id,
        "document_id": document_id,
    }
