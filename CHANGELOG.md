# Changelog

All important changes to R0N1N are recorded here.

## v0.6 — Document Memory

### Added

- SQLite document chunk storage
- TXT document uploads
- PDF text extraction and uploads
- Overlapping document chunking
- Document embedding generation
- Semantic document search
- Document context in chat responses
- Indexed document listing endpoint
- Document deletion endpoint
- Frontend indexed-document panel
- Frontend document refresh and deletion controls

### Verified

- TXT and PDF indexing
- Semantic retrieval from uploaded documents
- Document-aware answers using Llama 3
- Indexed document chunk counts
- Successful and missing-document deletion responses
- Frontend upload, listing, refresh, and deletion workflow

## v0.5 — Automatic Memory

### Added

- Automatic memory-candidate analysis
- Automatic creation of useful memories
- Existing-memory matching and updates
- Importance increases for repeated facts
- Duplicate-memory prevention

## v0.4 — Semantic Memory

### Added

- Nomic Embed Text integration
- Memory embeddings
- Cosine-similarity search
- Importance-weighted memory ranking
- Relevant long-term memory in chat prompts
- Memory service tests

## v0.3 — Long-Term Memory

### Added

- Long-term memory database model
- Memory API routes
- Conversation API routes
- Refactored chat, memory, and Ollama services
- Saved-conversation loading
- New Chat support

## v0.2 — Persistent Conversations

### Added

- SQLite database integration
- Persistent conversations and messages
- Automatic conversation titles
- Conversation history retrieval
- Conversation deletion

## v0.1 — Initial Build

### Added

- Ollama local AI integration
- Llama 3 model support
- FastAPI backend
- Browser-based chat interface
- Custom system prompt
- Temporary conversation memory
- Clear Chat endpoint and button
- Basic error handling
- Git version control