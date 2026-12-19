# RecallX - Intelligent Customer Memory Agent

RecallX is a local prototype for organizing customer profiles, conversations, preferences, support records, and documents in one place. Its Streamlit interface uses a local FastAPI REST API and SQLite database. Chat can use xAI Grok when configured, or a clearly identified local demo response when it is not.

> **Prototype notice:** RecallX has not been deployed and is not production-ready. Use fictional demonstration data only.

## Project Description

RecallX brings customer context together so a support representative can review a profile, past interactions, saved memories, and related documents before responding. It includes a rule-based analytics dashboard and an optional backend-only Grok integration for chat.

Grok is optional. No API key is required to run the application with demo responses. Analytics are rule-based sample/database summaries, not output from an AI model.

## Problem Statement

Customer details and support history are often spread across separate conversations and documents. When that context is hard to find, teams may repeat questions, miss customer preferences, or provide inconsistent follow-up.

## Proposed Solution

RecallX provides a single local interface for customer records and related context. Its API stores records in SQLite, extracts searchable text from supported uploads, and keeps conversation histories scoped to individual customers. When enabled and configured, the backend can send relevant context to xAI Grok to help formulate a response.

## Project Objectives

- Organize fictional customer profiles, preferences, memories, conversations, and support records.
- Provide customer-specific conversation history and context retrieval.
- Upload and search supported TXT, CSV, and PDF documents.
- Demonstrate a modular Streamlit frontend and FastAPI backend.
- Provide database-backed, rule-based overview analytics.
- Demonstrate optional AI-assisted chat without exposing the API key in the frontend.
- Keep the project straightforward to install and run locally.

## Key Features

The application has seven sections:

1. **Dashboard** - Sample/database-backed overview, recent activity, and navigation.
2. **Customer Management** - Search, view, create, and update customer records.
3. **AI Chat** - Customer-specific conversation history, clear-history control, and simulated or optional Grok responses.
4. **Customer Memory** - View, search, add, and remove customer-scoped memories.
5. **Document Library** - Upload, search, preview, and delete supported documents.
6. **AI Insights** - Rule-based summaries of interactions, topics, support requests, feedback, and unresolved items.
7. **Settings** - Profile and display preferences, privacy/consent controls, backend status, and confirmed demo-data reset.

### Document support

The implementation accepts **TXT**, **CSV**, and **PDF** files. PDF text is extracted with `pypdf`; CSV rows are converted to readable text. Uploads are limited to 5 MiB, and duplicate file content is detected by SHA-256 hash. Scanned PDFs without an extractable text layer may not produce readable content.

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | Python, Streamlit |
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite |
| AI integration | xAI Grok API through the OpenAI-compatible Python SDK |
| Frontend/API communication | REST over HTTP using `requests` |
| Document processing | TXT/CSV parsing and `pypdf` |
| Validation and tests | Pydantic and Pytest |

Dependency ranges are listed in [`requirements.txt`](requirements.txt) and [`requirements-backend.txt`](requirements-backend.txt).

## System Architecture

```text
Browser
   |
   v
Streamlit frontend (app.py, frontend/)
   |
   v
api_client.py -- REST on 127.0.0.1:8000
   |
   v
FastAPI (backend/app/main.py)
   +-- routes and request schemas
   +-- customer, memory, conversation, document, and analytics services
   +-- SQLite database (data/recallx.sqlite3)
   +-- uploaded files (data/uploads/)
   +-- optional xAI Grok client (backend only)
```

The backend initializes the schema, seeds missing fictional sample records, and imports bundled documents when it starts. Existing rows are not replaced by ordinary startup; bundled document imports use duplicate detection. The optional Grok call uses customer-scoped memories, assigned documents, recent conversation history, and the current message. The backend sets `store=False` on the provider request.

## Project Folder Structure

```text
RecallX-Frontend/
├── app.py
├── api_client.py
├── requirements.txt
├── requirements-backend.txt
├── README.md
├── .env.example
├── .gitignore
├── frontend/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── customers.py
│   ├── ai_chat.py
│   ├── customer_memory.py
│   ├── documents.py
│   ├── ai_insights.py
│   ├── settings.py
│   ├── assets/style.css
│   └── components/
│       ├── sidebar.py
│       ├── header.py
│       └── cards.py
├── backend/
│   ├── __init__.py
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── ai/grok_client.py
│       ├── database/
│       │   ├── db.py
│       │   └── models.py
│       ├── routes/
│       │   ├── analytics.py
│       │   ├── chat.py
│       │   ├── conversations.py
│       │   ├── customers.py
│       │   ├── documents.py
│       │   └── memories.py
│       ├── schemas/
│       │   ├── chat_schema.py
│       │   ├── customer_schema.py
│       │   └── document_schema.py
│       └── services/
│           ├── analytics_service.py
│           ├── chat_service.py
│           ├── conversation_service.py
│           ├── customer_service.py
│           ├── document_service.py
│           └── memory_service.py
├── data/
│   ├── documents/             # Five bundled fictional text examples
│   ├── sample_data/
│   │   └── sample_data.py
│   ├── uploads/               # Local uploaded files; do not commit
│   └── recallx.sqlite3        # Local database; do not commit
├── tests/
│   ├── conftest.py
│   ├── test_backend.py
│   ├── test_customers.py
│   ├── test_documents.py
│   ├── test_frontend.py
│   ├── test_grok.py
│   └── test_memories.py
└── docs/
    ├── api_documentation.md
    ├── database_design.md
    ├── project_overview.md
    ├── setup_guide.md
    └── system_architecture.md
```

The local `.env` file is intentionally not shown as a tracked project file. Create it from `.env.example`; `.gitignore` excludes it, the virtual environment, SQLite files, and private uploads.

## Installation Requirements

- Windows 10 or 11
- Python 3.11 recommended
- PowerShell
- Internet access to install Python packages
- An xAI API key only if live Grok responses are desired

Without an xAI key, the local demo chat remains available.

## Step-by-Step Installation

Open PowerShell and run these commands from the project directory:

```powershell
Set-Location 'C:\Users\kalya\Desktop\CMA\RecallX-Frontend'
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-backend.txt
```

If PowerShell activation is restricted, use the virtual environment's Python directly to install packages:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements-backend.txt
```

## Environment Variables and Grok API Setup

Create the local environment file if it does not already exist:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

To enable Grok, set the following values in `.env`:

```dotenv
XAI_API_KEY=your_xai_api_key
GROK_MODEL=grok-4.7
XAI_BASE_URL=https://api.grok.com/v1
```

Get an xAI API key from the [xAI console](https://console.x.ai/). Never paste a real key into source code, Streamlit UI, screenshots, or a public repository. Keep it in the backend's `.env`, which is ignored by Git. The Grok client is called by FastAPI; the frontend does not receive the key.

Relevant optional configuration:

| Variable | Purpose | Default |
|---|---|---|
| `GROK_MODEL` | xAI model name | `grok-4.7` |
| `XAI_BASE_URL` | xAI API base URL | `https://api.grok.com/v1` |
| `GROK_TIMEOUT_SECONDS` | Provider request timeout | `30` |
| `RECALLX_DB_PATH` | SQLite file location | `data/recallx.sqlite3` |
| `RECALLX_UPLOAD_DIRECTORY` | Local upload directory | `data/uploads/` |
| `RECALLX_API_URL` | API URL used by the Streamlit client | `http://127.0.0.1:8000` |

The backend loads `.env` on startup. The frontend client reads `RECALLX_API_URL` from its process environment; to override it, set it in the PowerShell terminal before launching Streamlit:

```powershell
$env:RECALLX_API_URL = 'http://127.0.0.1:8000'
```

With no key, or when the memory-consent control is off, chat uses the local demo response. When Grok is enabled, selected-customer context is sent from the backend to xAI. Use fictional data and review xAI's current data-handling terms before enabling the integration.

## How to Run the Backend

Open a PowerShell terminal in the project directory:

```powershell
Set-Location 'C:\Users\kalya\Desktop\CMA\RecallX-Frontend'
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

The backend binds to loopback (`127.0.0.1`). Check status at `http://127.0.0.1:8000/health`; FastAPI's interactive API documentation is at `http://127.0.0.1:8000/docs`.

## How to Run the Frontend

Keep the backend running. Open a **second** PowerShell terminal:

```powershell
Set-Location 'C:\Users\kalya\Desktop\CMA\RecallX-Frontend'
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Open the Streamlit address printed in the terminal, normally `http://localhost:8501`.

## API Endpoints

The local API includes the following routes:

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API name, readiness, and docs path |
| `GET` | `/health` | API and SQLite health |
| `GET` | `/customers` | List customers |
| `POST` | `/customers` | Create a customer |
| `GET` | `/customers/{customer_id}` | Retrieve a customer |
| `PUT` | `/customers/{customer_id}` | Update customer details |
| `POST` | `/documents/upload` | Upload a file as multipart form data (`file`, optional `customer_id`) |
| `GET` | `/documents` | List documents; optional `customer_id` and `limit` filters |
| `GET` | `/documents/search?q=...` | Search extracted document text; optional `customer_id` |
| `GET` | `/documents/{document_id}` | Retrieve document details and extracted text |
| `DELETE` | `/documents/{document_id}` | Delete a document record and its stored upload |
| `GET` | `/customers/{customer_id}/memories` | List customer memories; optional `q` filter |
| `GET` | `/memories/search?q=...` | Search memories; optional `customer_id` |
| `POST` | `/memories` | Create a memory |
| `DELETE` | `/memories/{memory_id}` | Delete a memory |
| `GET` | `/customers/{customer_id}/conversations` | Retrieve customer conversation history |
| `DELETE` | `/customers/{customer_id}/conversations` | Clear one customer's conversation history |
| `POST` | `/chat` | Save a customer message and return a Grok or demo response |
| `GET` | `/analytics/overview` | Retrieve database-backed analytics |
| `POST` | `/feedback` | Record customer feedback |
| `POST` | `/admin/reset-demo-data` | Confirmed reset and reload of fictional sample data |

For `/chat`, the JSON body includes `customer_id`, `message`, and optional `allow_grok` (default `true`). Set `allow_grok` to `false` to skip the provider call. The interactive docs at `/docs` show the validated request and response schemas.

**Reset warning:** `/admin/reset-demo-data` requires `{"confirm": true}`. It clears the current application records and stored document uploads, then reloads the bundled fictional records and sample documents. Do not use it with real data.

## Database Description

SQLite is stored at `data/recallx.sqlite3` by default. The schema contains these tables:

| Table | Stored information |
|---|---|
| `customers` | Customer profiles and preferences |
| `documents` | Document metadata, extracted text, content hash, and optional customer association |
| `memories` | Customer-scoped memory notes |
| `conversations` | Customer-scoped user and assistant messages |
| `support_tickets` | Basic topic, issue description, and status |
| `feedback` | Customer-linked ratings, sentiment, and comments |

Schema initialization creates missing tables without dropping existing tables. Keep database and upload files out of public repositories. Back up the database before manual changes or resets.

## Sample Data and Testing

The project includes fictional seed records in `data/sample_data/sample_data.py` and five bundled text documents in `data/documents/`. The backend imports these examples at startup and avoids re-importing matching document content. Do not use real customer information in the demo.

Run the automated tests from the project root:

```powershell
.\.venv\Scripts\Activate.ps1
pytest -q
```

Tests cover API behavior, customer and memory scoping, document extraction and validation, frontend page rendering, and mocked Grok requests. Backend tests use temporary database and upload locations rather than the persistent project database.

## Screenshots

Screenshots are not included yet. Add genuine captures of the running application in this section before publishing the project.

<!-- Screenshot placeholder: Dashboard -->

<!-- Screenshot placeholder: Customer Management -->

<!-- Screenshot placeholder: AI Chat -->

<!-- Screenshot placeholder: Customer Memory -->

<!-- Screenshot placeholder: Document Library and AI Insights -->

## Future Enhancements

Potential future work, not currently implemented:

- Add authentication and role-based access control.
- Add database migrations and a production database option.
- Add configurable retention, backup, and deletion policies.
- Add broader document formats and OCR for scanned PDFs.
- Add deployment automation and production monitoring after a security review.
- Add more user-facing analytics and documented accessibility checks.

## Security Considerations

- The backend is configured to bind to `127.0.0.1`; it has no production authentication or authorization.
- Keep `XAI_API_KEY` in the backend `.env` only. Do not commit `.env` or paste a key into source files.
- The `.gitignore` excludes `.env`, `.venv/`, SQLite database files, and private uploads. Review `git status` before publishing.
- When Grok is enabled and consent is allowed, relevant selected-customer context and the message are sent to xAI. Provider data handling is governed by xAI's current terms.
- The local consent control is a demo preference, not a regulated consent-management system.
- Use fictional records only. Do not expose this prototype to the public internet or use it for production customer data without a security and privacy review.

## Current Project Status

RecallX is a **local full-stack prototype** with a Streamlit frontend, FastAPI backend, SQLite persistence, TXT/CSV/PDF document handling, sample data, and an optional Grok client. It has not been deployed and should not be described as production-ready.

The latest recorded test run in this workspace completed with **26 passed** and one Starlette/httpx deprecation warning. The Grok integration was tested with mocks; a live xAI API request was not verified because no valid xAI key was configured.

## Author / Credits

- **Author:** Add your name, college, or project team before publishing.
- **Frameworks and libraries:** [Streamlit](https://streamlit.io/), [FastAPI](https://fastapi.tiangolo.com/), [SQLite](https://www.sqlite.org/), [Pydantic](https://docs.pydantic.dev/), [Pytest](https://pytest.org/), and [pypdf](https://pypi.org/project/pypdf/).
- **Optional AI provider:** [xAI](https://docs.x.ai/). The xAI integration is optional and requires a separately configured API key.

## License

No `LICENSE` file is currently included, so this project does not declare an open-source license. Add a license file and confirm the applicable terms before redistributing or reusing the project.
