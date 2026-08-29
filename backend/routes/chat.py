from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from services.memory_analyzer import analyze_memory_candidate
from services.document_service import search_document_chunks
from services.memory_service import (
    build_relevant_memory_context,
    save_memory,
)

import models
from database import SessionLocal
from services.ollama_service import get_ollama_reply

router = APIRouter()

SYSTEM_PROMPT = """
You are R0N1N, Mike's personal AI assistant.

Your personality:
- Clear
- Helpful
- Calm
- Beginner-friendly
- Practical

Your job:
- Explain things simply
- Help Mike learn
- Help with beginner cybersecurity topics
- Help with web design and technology projects
- Remember information from the current conversation

Rules:
- Keep answers easy to follow
- Use step-by-step explanations when helpful
- Be honest when you are unsure
- Do not make explanations overly technical unless requested
"""


class ChatRequest(BaseModel):
    message: str
    conversation_id: int | None = None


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


@router.post("/chat")
def chat_with_ollama(
    data: ChatRequest,
    database: Session = Depends(get_database),
):
    user_message = data.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    try:
        memory_candidate = analyze_memory_candidate(user_message)

        if memory_candidate["should_save"]:
            save_memory(
                database=database,
                key=memory_candidate["key"],
                value=memory_candidate["value"],
                importance=memory_candidate["importance"],
            )

    except Exception as memory_error:
        print(f"Memory analyzer error: {memory_error}")

    conversation = None

    if data.conversation_id is not None:
        conversation = (
            database.query(models.Conversation)
            .filter(models.Conversation.id == data.conversation_id)
            .first()
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

    if conversation is None:
        title = user_message[:50]
        conversation = create_conversation(database, title=title)

    if conversation.title == "New Chat" and user_message:
        conversation.title = user_message[:50]
        database.commit()
        database.refresh(conversation)

    saved_messages = (
        database.query(models.Message)
        .filter(models.Message.conversation_id == conversation.id)
        .order_by(models.Message.created_at.asc())
        .all()
    )

    
    memory_context = build_relevant_memory_context(
        database=database,
        query=user_message,
    )

    document_results = search_document_chunks(
        database=database,
        query=user_message,
        limit=3,
        min_similarity=0.50,
    )

    document_context = "\n\n".join(
        f"[Source: {chunk.filename}, chunk {chunk.chunk_index}]\n{chunk.content}"
        for chunk, score in document_results
    )

    if not document_context:
        document_context = "No relevant document context found."

    memory_aware_prompt = f"""
{SYSTEM_PROMPT}

Relevant long-term memories about Mike:
{memory_context}

Relevant information from uploaded documents:
{document_context}

Instructions:
- Use long-term memories only if they help answer Mike's current question.
- Use document information when it is relevant to the question.
- Do not invent information that is not present in the document context.
- If the answer depends on an uploaded document but the relevant information is not available, say so.
- Do not mention the memory database unless Mike asks about it.
"""

    ollama_messages = [
        {
            "role": "system",
            "content": memory_aware_prompt,
        }
    ]
    for saved_message in saved_messages:
        ollama_messages.append(
            {
                "role": saved_message.role,
                "content": saved_message.content,
            }
        )

    ollama_messages.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    try:
        assistant_reply = get_ollama_reply(
            model="llama3",
            messages=ollama_messages,
        )

        user_record = models.Message(
            conversation_id=conversation.id,
            role="user",
            content=user_message,
        )

        assistant_record = models.Message(
            conversation_id=conversation.id,
            role="assistant",
            content=assistant_reply,
        )

        database.add(user_record)
        database.add(assistant_record)
        database.commit()

        return {
            "reply": assistant_reply,
            "conversation_id": conversation.id,
            "conversation_title": conversation.title,
        }

    except Exception as error:
        database.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Ollama error: {error}",
        )