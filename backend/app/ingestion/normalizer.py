import re
from langchain_core.documents import Document


def normalize_text(text: str) -> str:
    """Collapse whitespace, strip null bytes, and trim."""
    text = text.replace("\x00", "")
    text = re.sub(r"\n{3,}", "\n\n", text)   # more than 2 newlines → 2
    text = re.sub(r"[ \t]+", " ", text)       # multiple spaces/tabs → one space
    return text.strip()


def normalize_documents(documents: list[Document]) -> list[Document]:
    """
    Normalize text content and format of each Document in-place.
    Drops documents that become empty after normalization.
    """
    result = []
    for doc in documents:
        clean = normalize_text(doc.page_content)
        if clean:
            doc.page_content = clean
            result.append(doc)
    return result
