# R0N1N

R0N1N is a personal AI assistant that runs locally using Ollama. It includes persistent conversations, semantic long-term memory, automatic memory extraction, and document-based question answering.

## Current Features

- Offline AI chat using Llama 3
- FastAPI REST API backend
- HTML, CSS, and JavaScript frontend
- Persistent SQLite conversation history
- Multiple saved conversations
- Automatic conversation titles
- Semantic long-term memory using embeddings
- Automatic memory creation and updating
- Document uploads through the frontend
- TXT and PDF document support
- Automatic text chunking and embedding
- Semantic document retrieval
- Document-aware chat responses
- Indexed document list with chunk counts
- Document deletion through the API and frontend
- Clear Chat function
- Custom assistant personality

## Technology

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Ollama
- Llama 3
- Nomic Embed Text
- HTML
- CSS
- JavaScript
- Git and GitHub

## Current Version

v0.6 — Document Memory

## Project Structure

- `backend` — FastAPI routes, database models, and AI services
- `frontend` — R0N1N browser interface
- `notes` — Development notes
- `CHANGELOG.md` — Completed version history
- `ROADMAP.md` — Planned development milestones

## Running R0N1N

Start the backend:

```powershell
cd C:\ronin\backend
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload