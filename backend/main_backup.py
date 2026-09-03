from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from services.ollama_service import get_ollama_reply
from pydantic import BaseModel
from sqlalchemy.orm import Session
from routes.chat import router as chat_router

import models
from database import Base, SessionLocal, engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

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


@app.get("/")
def read_root(database: Session = Depends(get_database)):
    conversation_count = database.query(models.Conversation).count()
    message_count = database.query(models.Message).count()

    return {
        "message": "R0N1N backend is running",
        "conversations": conversation_count,
        "saved_messages": message_count,
    }


@app.get("/conversations")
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


@app.get("/conversations/{conversation_id}")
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


@app.post("/new_chat")
def new_chat(database: Session = Depends(get_database)):
    conversation = create_conversation(database)

    return {
        "id": conversation.id,
        "title": conversation.title,
        "message": "Started a new chat.",
    }


@app.post("/chat")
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
    if (
        conversation.title == "New Chat"
        and user_message
    ):
        conversation.title = user_message[:50]
        database.commit()
        database.refresh(conversation)

    saved_messages = (
        database.query(models.Message)
        .filter(models.Message.conversation_id == conversation.id)
        .order_by(models.Message.created_at.asc())
        .all()
    )

    ollama_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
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


@app.post("/clear")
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