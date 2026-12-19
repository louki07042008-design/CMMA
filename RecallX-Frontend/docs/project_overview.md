# RecallX project overview

RecallX demonstrates an intelligent customer-memory workflow using fictional sample data. Its Streamlit interface provides the dashboard, customer records, chat, memory management, document library, analytics, and settings. The frontend calls a local FastAPI REST API; SQLite and the local upload directory persist application data.

## Main capabilities

- View seeded customers, memories, conversations, analytics, and documents.
- Create and update customer records and manage customer-scoped memories.
- Upload TXT, CSV, and PDF files, extract searchable text, preview, and remove documents.
- Keep independent conversation history per customer.
- Use a rule-based local demo response by default, or optionally request a contextual xAI Grok response.
- Send a selected customer's context to xAI only when a key is configured and the frontend consent toggle allows it.
- Reset demo records through an explicitly confirmed API action.

All bundled records are fictional. RecallX is a local development/demo application, not a production customer-data system.

## Starting points

- Streamlit entry point: `app.py`
- FastAPI entry point: `backend/app/main.py`
- HTTP client: `api_client.py`
- Persistent database: `data/recallx.sqlite3`
- Setup: [setup_guide.md](setup_guide.md)
