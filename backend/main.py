from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from routes.chat import router as chat_router
from routes.conversations import router as conversations_router
from routes.memory import router as memory_router
from routes.documents import router as documents_router


import models
from database import Base, SessionLocal, engine

Base.metadata.create_all(bind=engine)

app = FastAPI()


app.include_router(chat_router)
app.include_router(conversations_router)
app.include_router(memory_router)
app.include_router(documents_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)




def get_database():
    database = SessionLocal()

    try:
        yield database
    finally:
        database.close()



@app.get("/")
def read_root(database: Session = Depends(get_database)):
    conversation_count = database.query(models.Conversation).count()
    message_count = database.query(models.Message).count()

    return {
        "message": "R0N1N backend is running",
        "conversations": conversation_count,
        "saved_messages": message_count,
    }
