# Setup guide

## Requirements

- Windows 10/11 and Python 3.11 (Python 3.10+ may also work with the declared dependencies).
- PowerShell.
- An xAI API key only if you want live Grok replies. Local demo chat does not require a key.

## Install

Run from the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-backend.txt
```

The frontend dependency file contains Streamlit and its UI/client requirements. The backend dependency file contains FastAPI, Uvicorn, file upload/PDF support, OpenAI-compatible xAI client, dotenv, and pytest.

## Configure optional Grok

The root `.env` is ignored by Git. It should contain:

```dotenv
XAI_API_KEY=your_xai_api_key
GROK_MODEL=grok-4.7
XAI_BASE_URL=https://api.grok.com/v1
```

Obtain a valid key from the xAI console, never paste it into frontend code or commit it. The model name and API endpoint are configurable. Without a key, or when customer memory consent is disabled, RecallX uses its local demo response. When enabled, relevant customer-scoped context is sent from the backend to xAI; only use fictional data.

## Run the application

Open two PowerShell terminals in the project root.

Terminal 1, backend:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2, frontend:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Use the frontend URL printed by Streamlit, normally `http://localhost:8501`. Verify the backend at `http://127.0.0.1:8000/health`; visit `/docs` for the interactive API reference.

## Run tests

```powershell
pytest -q
```

Tests should use temporary SQLite and upload paths. For an isolated manual run, these can be set before starting the backend:

```powershell
$env:RECALLX_DB_PATH = "$PWD\data\recallx-test.sqlite3"
$env:RECALLX_UPLOAD_DIRECTORY = "$PWD\data\uploads-test"
```

Clear these environment variables from that terminal after use. Never point a destructive test at the real demo database or upload directory.

## References

- xAI developer documentation: <https://docs.x.ai/>
- xAI console: <https://console.x.ai/>
