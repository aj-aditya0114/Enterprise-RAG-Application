from qdrant_client import QdrantClient, models
from langchain_qdrant import QdrantVectorStore
from app.core.config import settings

from app.ingestion.embedding import get_embedding_model


QDRANT_URL = settings.QDRANT_URL
COLLECTION_NAME = "enterprise_documents"

# Connect to Qdrant
client = QdrantClient(url=QDRANT_URL)

# Load the same embedding model used during ingestion
embedding_model = get_embedding_model()


def get_vector_store():
    """
    Connect LangChain with an existing Qdrant collection.
    """
    return QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embedding_model
    )


def create_collection():
    """
    Create the Qdrant collection if it does not exist.
    """
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=384,
                distance=models.Distance.COSINE
            )
        )
        print("Qdrant collection created successfully")


def store_documents(
    chunks,
    tenant_id: str,
    document_id: str
):
    """
    Add document chunks to Qdrant.
    """
    if not tenant_id or not document_id:
        raise ValueError("tenant_id and document_id are required")
    create_collection()
    # Add tenant and document metadata to every chunk
    for index, chunk in enumerate(chunks):
        chunk.metadata["tenant_id"] = tenant_id
        chunk.metadata["document_id"] = document_id
        chunk.metadata["chunk_index"] = index
    vector_store = get_vector_store()
    vector_store.add_documents(documents=chunks)
    print(f"Successfully stored {len(chunks)} chunks in Qdrant")


def retrieve_documents(
    query: str,
    tenant_id: str,
    k: int = 4
):
    """
    Retrieve relevant chunks for a query.
    Results are restricted to the requested tenant.
    """
    if not query.strip():
        raise ValueError("Query cannot be empty")

    if not tenant_id:
        raise ValueError("tenant_id is required")

    vector_store = get_vector_store()

    # Tenant-level metadata filter
    tenant_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="metadata.tenant_id",
                match=models.MatchValue(value=tenant_id)
            )
        ]
    )

    results = vector_store.similarity_search_with_score(
        query=query,
        k=k,
        filter=tenant_filter
    )

    return results
