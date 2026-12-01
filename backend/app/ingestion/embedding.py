from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

embedding_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True},
)


def get_embedding_model() -> HuggingFaceEmbeddings:
    return embedding_model


def generate_embeddings(chunks: list[Document]) -> list[list[float]]:
    """
    Return one float vector per chunk (same order as input).
    """
    if not chunks:
        raise ValueError("No chunks provided for embedding")
    texts = [chunk.page_content for chunk in chunks]
    vectors = embedding_model.embed_documents(texts)
    if len(vectors) != len(chunks):
        raise ValueError("Embedding count does not match chunk count")
    return vectors
