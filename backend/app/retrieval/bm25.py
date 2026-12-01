import os
import pickle
from rank_bm25 import BM25Okapi
from langchain_core.documents import Document

# Default path for the persisted BM25 index
_DEFAULT_INDEX_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "bm25_index.pkl"
)


def _tokenize(text: str) -> list[str]:
    return text.lower().split()


def build_bm25_index(
    chunks: list[Document],
    index_path: str = _DEFAULT_INDEX_PATH,
) -> BM25Okapi:
    """
    Build a BM25 keyword index from chunks and persist it to disk.
    Returns the BM25Okapi instance.
    """
    corpus = [_tokenize(chunk.page_content) for chunk in chunks]
    index = BM25Okapi(corpus)

    # Persist index + original chunks so we can return Documents on search
    with open(index_path, "wb") as f:
        pickle.dump({"index": index, "chunks": chunks}, f)

    print(f"BM25 index built: {len(chunks)} chunks -> {index_path}")
    return index


def load_bm25_index(index_path: str = _DEFAULT_INDEX_PATH):
    """
    Load a previously saved BM25 index from disk.
    Returns (BM25Okapi, list[Document]).
    """
    if not os.path.exists(index_path):
        raise FileNotFoundError(f"BM25 index not found at {index_path}")
    with open(index_path, "rb") as f:
        data = pickle.load(f)
    return data["index"], data["chunks"]


def bm25_search(
    query: str,
    tenant_id: str,
    k: int = 4,
    index_path: str = _DEFAULT_INDEX_PATH,
) -> list[Document]:
    """
    Keyword search over the BM25 index.
    Results are filtered to the requested tenant.
    """
    index, chunks = load_bm25_index(index_path)
    scores = index.get_scores(_tokenize(query))

    # Pair each chunk with its score, filter by tenant, sort descending
    ranked = sorted(
        [
            (chunk, score)
            for chunk, score in zip(chunks, scores)
            if chunk.metadata.get("tenant_id") == tenant_id
        ],
        key=lambda x: x[1],
        reverse=True,
    )
    return [chunk for chunk, _ in ranked[:k]]
