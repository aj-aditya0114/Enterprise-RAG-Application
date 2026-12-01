import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.ingestion.loader import load_pdf
from app.ingestion.chunker import split_documents
from app.ingestion.embedding import generate_embeddings, get_embedding_model

pdf_path = "uploads/sample_enterprise_rag_document.pdf"

# Step 1: Load PDF
documents = load_pdf(pdf_path)
print("Pages loaded:", len(documents))

# Step 2: Split into chunks
chunks = split_documents(documents)
print("Total chunks:", len(chunks))

# Step 3: Validate embeddings
generate_embeddings(chunks)

model = get_embedding_model()
vector = model.embed_query("What is this document about?")

print("Embedding dimensions:", len(vector))
print("First 5 values:", vector[:5])
