# System architecture

```text
Browser
  |
  v
Streamlit (app.py; frontend/)
  |
  v
api_client.py -- HTTP on 127.0.0.1:8000
  |
  v
FastAPI (backend/app/main.py)
  +-- routes/       Request handling and HTTP status codes
  +-- schemas/      Pydantic input/output validation
  +-- services/     Customer, document, memory, chat, and analytics logic
  +-- database/     SQLite schema and connection helpers
  +-- ai/           Optional xAI Grok client
  |
  +--> data/recallx.sqlite3
  +--> data/uploads/
  +--> data/documents/ (bundled examples)
  |
  +--> xAI API (optional, outbound from backend only)
```

## Startup and persistence

FastAPI's lifespan handler initializes the database idempotently, seeds sample records without replacing existing records, and imports bundled documents with duplicate detection. Existing SQLite records and upload files are retained. The database and upload paths can be overridden with `RECALLX_DB_PATH` and `RECALLX_UPLOAD_DIRECTORY`.

The default server binds to `127.0.0.1`; do not expose this demo service to an untrusted network without adding appropriate authentication and deployment security.

## Chat and customer scoping

The chat service first resolves the selected customer, then queries that customer's memories, assigned documents, and recent conversations. Only this context is included in a configured Grok request. The system prompt treats retrieved content as reference data and directs the model not to disclose other customers' information. xAI is called only from the backend, and the request sets response storage off. If Grok is unavailable or consent is disabled, a labeled local response is used.

The consent control is a per-session frontend setting. It should not be treated as a durable or regulated consent-management mechanism.

## Module responsibilities

- `frontend/`: Page rendering and Streamlit state.
- `api_client.py`: HTTP requests, API URL configuration, and user-facing API errors.
- `backend/app/routes/`: REST endpoint definitions.
- `backend/app/services/`: Business logic and database-backed workflows.
- `backend/app/database/`: SQLite schema, connections, and initialization.
- `backend/app/ai/`: Optional provider integration.
- `backend/app/schemas/`: Validated API payloads.
