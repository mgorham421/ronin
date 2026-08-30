from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import SessionLocal
from services.document_service import save_document_text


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


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    database: Session = Depends(get_database),
):
    filename = file.filename or ""

    if not filename.lower().endswith(".txt"):
        raise HTTPException(
            status_code=400,
            detail="Only .txt files are supported right now.",
        )

    try:
        raw_content = await file.read()

        text = raw_content.decode("utf-8")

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

    except Exception as error:
        database.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to upload document: {error}",
        )