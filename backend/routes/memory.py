from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

import models
from database import SessionLocal
from services.memory_service import (
    delete_memory,
    get_memories,
    get_memory,
    save_memory,
)

router = APIRouter()


class MemoryCreate(BaseModel):
    key: str
    value: str


class MemoryResponse(BaseModel):
    id: int
    key: str
    value: str
    importance: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    model_config = {
        "from_attributes": True,
    }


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

@router.post("/memory", response_model=MemoryResponse, tags=["Memory"])
def create_or_update_memory(
    memory_data: MemoryCreate,
    database: Session = Depends(get_database),
):
    return save_memory(
        database=database,
        key=memory_data.key,
        value=memory_data.value,
    )


@router.get("/memory", response_model=list[MemoryResponse], tags=["Memory"])
def list_memories(
    database: Session = Depends(get_database),
):
    return get_memories(database)


@router.get(
    "/memory/{key}",
    response_model=MemoryResponse,
    tags=["Memory"],
)
def read_memory(
    key: str,
    database: Session = Depends(get_database),
):
    memory = get_memory(database, key)

    if memory is None:
        raise HTTPException(
            status_code=404,
            detail="Memory not found.",
        )

    return memory


@router.delete("/memory/{key}", tags=["Memory"])
def remove_memory(
    key: str,
    database: Session = Depends(get_database),
):
    deleted = delete_memory(database, key)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Memory not found.",
        )

    return {
        "message": "Memory deleted.",
        "key": key,
    }