import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=False)

DATABASE_PATH = Path(
    os.environ.get("RECALLX_DB_PATH", PROJECT_ROOT / "data" / "recallx.sqlite3")
).expanduser().resolve()
UPLOAD_DIRECTORY = Path(
    os.environ.get("RECALLX_UPLOAD_DIRECTORY", PROJECT_ROOT / "data" / "uploads")
).expanduser().resolve()
SAMPLE_DOCUMENT_DIRECTORY = PROJECT_ROOT / "data" / "documents"
MAX_UPLOAD_BYTES = 5 * 1024 * 1024

XAI_API_KEY = os.environ.get("XAI_API_KEY", "").strip()
GROK_MODEL = os.environ.get("GROK_MODEL", "grok-4.7").strip() or "grok-4.7"
XAI_BASE_URL = os.environ.get("XAI_BASE_URL", "https://api.grok.com/v1").rstrip("/")
GROK_TIMEOUT_SECONDS = float(os.environ.get("GROK_TIMEOUT_SECONDS", "30"))
