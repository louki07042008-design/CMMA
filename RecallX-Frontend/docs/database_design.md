# Database design

RecallX uses SQLite at `data/recallx.sqlite3` by default. The schema is initialized with `CREATE TABLE IF NOT EXISTS`, so startup does not drop existing tables. The database location can be overridden with `RECALLX_DB_PATH`.

## Tables

| Table | Purpose |
|---|---|
| `customers` | Customer identifier, display name, contact/demo details, status, and preferences |
| `documents` | Original filename, safe stored filename, optional customer owner, extracted content, content hash, and timestamps |
| `memories` | Customer-scoped memory title, category, content, and timestamps |
| `conversations` | Customer-scoped user/assistant messages, exchange identifier, provider label, and timestamp |
| `support_tickets` | Basic topic and issue tracking derived from conversation messages |
| `feedback` | Customer-linked ratings, sentiment, and optional comments |

Foreign-key relationships tie memories, conversations, tickets, and feedback to customer records. Documents may be global or assigned to one customer. Queries used for chat and customer views are scoped by customer identifier.

## File storage and duplicate detection

Uploaded file bytes are saved under `data/uploads/`; extracted text and metadata are stored in SQLite. TXT, CSV, and PDF are supported with a 5 MiB upload cap. The service hashes document content to avoid repeat imports. Bundled sample files stay under `data/documents/`.

The database contains local demo data and should be backed up before manual schema or data changes. The reset operation is intended only for the fictional demo dataset and requires explicit confirmation.
