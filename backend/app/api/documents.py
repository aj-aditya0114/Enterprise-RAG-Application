import os
import tempfile
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.ingestion.pipeline import ingest_document

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    document_id = str(uuid4())
    # Development-only identity — replace with authenticated tenant context.
    tenant_id = "dev-tenant"
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(await file.read())
            temp_path = tmp.name

        summary = ingest_document(
            file_path=temp_path,
            tenant_id=tenant_id,
            document_id=document_id,
        )

        return {
            "message": "Document processed successfully",
            "document_id": document_id,
            "filename": file.filename,
            "total_chunks": summary["chunks"],
            "status": "completed",
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
