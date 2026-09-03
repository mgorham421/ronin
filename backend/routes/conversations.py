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


def create_conversation(
    database: Session,
    title: str = "New Chat",
) -> models.Conversation:
    conversation = models.Conversation(title=title)

    database.add(conversation)
    database.commit()
    database.refresh(conversation)

    return conversation


@router.get("/conversations")
def get_conversations(database: Session = Depends(get_database)):
    conversations = (
        database.query(models.Conversation)
        .order_by(models.Conversation.created_at.desc())
        .all()
    )

    return [
        {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at,
        }
        for conversation in conversations
    ]


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    database: Session = Depends(get_database),
):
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

    return {
        "id": conversation.id,
        "title": conversation.title,
        "created_at": conversation.created_at,
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
            }
            for message in conversation.messages
        ],
    }


@router.post("/new_chat")
def new_chat(database: Session = Depends(get_database)):
    conversation = create_conversation(database)

    return {
        "id": conversation.id,
        "title": conversation.title,
        "message": "Started a new chat.",
    }