from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

# Lightweight cross-encoder — no extra download needed if sentence-transformers is installed
_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
_cross_encoder = None


def _get_cross_encoder() -> CrossEncoder:
    global _cross_encoder
    if _cross_encoder is None:
        _cross_encoder = CrossEncoder(_MODEL_NAME)
    return _cross_encoder


def rerank(query: str, documents: list[Document], top_k: int) -> list[Document]:
    """
    Score each document against the query with a cross-encoder and return
    the top_k documents sorted by relevance score descending.
    """
    if not documents:
        return []

    encoder = _get_cross_encoder()
    pairs = [(query, doc.page_content) for doc in documents]
    scores = encoder.predict(pairs)

    ranked = sorted(zip(documents, scores), key=lambda x: x[1], reverse=True)
    return [doc for doc, _ in ranked[:top_k]]
