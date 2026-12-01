from qdrant_client import QdrantClient, models
from uuid import uuid4

from app.core.config import settings

client = QdrantClient(
    url=settings.QDRANT_URL
)


def initialize_collection():
    collections = client.get_collections()
    exists = any(
        collection.name == settings.QDRANT_COLLECTION
        for collection in collections.collections
    )
    if not exists:
        client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=models.VectorParams(
                size=384,
                distance=models.Distance.COSINE
            )
        )


def store_chunks(chunks, embeddings, document_id, tenant_id):
    points = []

    for chunk, embedding in zip(chunks, embeddings):
        points.append(
            models.PointStruct(
                id=str(uuid4()),
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "tenant_id": tenant_id,
                    "text": chunk["text"],
                    "page": chunk["page"],
                    "chunk_index": chunk["chunk_index"]
                }
            )
        )
    client.upsert(
        collection_name=settings.QDRANT_COLLECTION,
        points=points,
        wait=True
    )
    return len(points)