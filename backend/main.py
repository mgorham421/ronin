from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ollama import chat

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

# Temporary conversation memory.
# This resets whenever the backend restarts.
conversation_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def read_root():
    return {
        "message": "R0N1N backend is running",
        "memory_messages": len(conversation_history) - 1
    }


@app.post("/chat")
def chat_with_ollama(data: ChatRequest):
    user_message = data.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    conversation_history.append(
        {
            "role": "user",
            "content": user_message
        }
    )

    try:
        response = chat(
            model="llama3",
            messages=conversation_history
        )

        assistant_reply = response["message"]["content"]

        conversation_history.append(
            {
                "role": "assistant",
                "content": assistant_reply
            }
        )

        return {
            "reply": assistant_reply
        }

    except Exception as error:
        # Remove the latest user message if Ollama fails.
        conversation_history.pop()

        raise HTTPException(
            status_code=500,
            detail=f"Ollama error: {error}"
        )


@app.post("/clear")
def clear_conversation():
    conversation_history.clear()

    conversation_history.append(
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    )

    return {
        "message": "Conversation memory cleared."
    }