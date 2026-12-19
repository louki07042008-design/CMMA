# Local API documentation

The FastAPI application defaults to `http://127.0.0.1:8000`; interactive OpenAPI documentation is available at `/docs`.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | API and SQLite health |
| `GET` | `/customers` | List customers |
| `POST` | `/customers` | Create a customer |
| `GET` | `/customers/{customer_id}` | Retrieve a customer |
| `PUT` | `/customers/{customer_id}` | Update customer fields |
| `POST` | `/documents/upload` | Upload a TXT, CSV, or PDF; multipart fields `file` and optional `customer_id` |
| `GET` | `/documents` | List documents, optionally filtered by `customer_id` |
| `GET` | `/documents/search?q=...` | Search extracted document content |
| `GET` | `/documents/{document_id}` | Retrieve document metadata and extracted text |
| `DELETE` | `/documents/{document_id}` | Delete document record and stored file |
| `GET` | `/customers/{customer_id}/memories` | List a customer's memories; optional `q` filter |
| `GET` | `/memories/search?q=...` | Search memories |
| `POST` | `/memories` | Create a customer memory |
| `DELETE` | `/memories/{memory_id}` | Delete a memory |
| `GET` | `/customers/{customer_id}/conversations` | Retrieve one customer's conversation history |
| `DELETE` | `/customers/{customer_id}/conversations` | Clear one customer's conversation history |
| `POST` | `/chat` | Save a message and return a Grok or local demo response |
| `GET` | `/analytics/overview` | Database-backed counts and summary analytics |
| `POST` | `/feedback` | Record customer feedback |
| `POST` | `/admin/reset-demo-data` | Confirmed reset and reseed of fictional demo data |

### Chat example

```json
{
  "customer_id": "CUST-001",
  "message": "Can you help me with my order?",
  "allow_grok": true
}
```

Setting `allow_grok` to `false` prevents the provider call and selects the local demo response. The endpoint returns the customer ID, response, provider label, optional warning, relevant context identifiers, and stored message information. The API validates required fields and returns standard 4xx responses for invalid or missing records.

Do not expose this local demo API publicly. It does not implement production authentication.
