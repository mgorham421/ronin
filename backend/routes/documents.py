from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import SessionLocal
from services.document_service import (
    delete_document_chunks,
    list_documents,
    save_document_text,
)

from io import BytesIO
from pypdf import PdfReader


router = APIRouter(
    prefix="/documents",
    tags=["documents"],
)


def get_database():
    database = SessionLocal()

    try:
        yield database
    finally:
        database.close()


@router.get("")
def get_documents(
    database: Session = Depends(get_database),
):
    documents = list_documents(database)

    return {
        "documents": documents,
        "document_count": len(documents),
}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    database: Session = Depends(get_database),
):
    filename = file.filename or ""
    extension = filename.lower()

    try:
        raw_content = await file.read()

        if extension.endswith(".txt"):
            text = raw_content.decode("utf-8")

        elif extension.endswith(".pdf"):
            reader = PdfReader(BytesIO(raw_content))

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

            if not text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="No readable text was found in the PDF.",
                )

        else:
            raise HTTPException(
                status_code=400,
                detail="Only .txt and .pdf files are supported right now.",
            )

        delete_document_chunks(
            database=database,
            filename=filename,
        )

        saved_chunks = save_document_text(
            database=database,
            filename=filename,
            text=text,
        )

        return {
            "filename": filename,
            "chunks_saved": len(saved_chunks),
            "message": "Document uploaded and indexed successfully.",
        }

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the text file as UTF-8.",
        )

    except HTTPException:
        raise

    except Exception as error:
        database.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to upload document: {error}",
        )

@router.delete("/{filename}")
def delete_document(
    filename: str,
    database: Session = Depends(get_database),
):
    try:
        deleted_chunks = delete_document_chunks(
            database=database,
            filename=filename,
        )

        if deleted_chunks == 0:
            raise HTTPException(
                status_code=404,
                detail="Document not found.",
            )

        return {
            "filename": filename,
            "chunks_deleted": deleted_chunks,
            "message": "Document deleted successfully.",
        }

    except HTTPException:
        raise

    except Exception as error:
        database.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to delete document: {error}",
            )