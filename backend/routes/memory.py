from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
from database import SessionLocal

router = APIRouter()


def get_database():
    database = SessionLocal()

    try:
        yield database
    finally:
        database.close()


@router.post("/clear")
def clear_conversation(
    conversation_id: int | None = None,
    database: Session = Depends(get_database),
):
    if conversation_id is None:
        return {
            "message": "No conversation was selected.",
        }

    conversation = (
        database.query(models.Conversation)
        .filter(models.Conversation.id == conversation_id)
        .first()
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    database.delete(conversation)
    database.commit()

    return {
        "message": "Conversation deleted.",
    }