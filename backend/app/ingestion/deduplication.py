import hashlib
from langchain_core.documents import Document

def _hash(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()

def deduplicate_documents(documents: list[Document]) -> list[Document]:
    """
    Remove documents with identical page content.
    First occurrence is kept; duplicates are dropped.
    """
    seen = set()
    result = []
    for doc in documents:
        h = _hash(doc.page_content)
        if h not in seen:
            seen.add(h)
            result.append(doc)
    removed = len(documents) - len(result)
    if removed:
        print(f"Deduplication: removed {removed} duplicate page(s)")
    return result
