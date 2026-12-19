import csv
import hashlib
import io
import logging
import re
import sqlite3
import uuid
from pathlib import Path

from pypdf import PdfReader

from backend.app.config import (
    MAX_UPLOAD_BYTES,
    SAMPLE_DOCUMENT_DIRECTORY,
    UPLOAD_DIRECTORY,
)
from backend.app.database.db import connect


LOGGER = logging.getLogger(__name__)
ALLOWED_EXTENSIONS = {".txt", ".csv", ".pdf"}
MEMORY_LABELS = {
    "preference": "Preference",
    "interest": "Interest",
    "topic": "Topic",
    "summary": "Summary",
    "interaction": "Interaction",
}


class DocumentProcessingError(ValueError):
    """Raised when an uploaded document cannot be accepted or read."""


def _safe_filename(filename: str) -> str:
    normalized = filename.replace("\\", "/").split("/")[-1].strip()
    if not normalized or normalized in {".", ".."}:
        raise DocumentProcessingError("Choose a file with a valid name.")
    return normalized[:180]


def _decode_text(payload: bytes) -> str:
    if b"\x00" in payload:
        raise DocumentProcessingError("This file does not contain readable text.")
    try:
        text = payload.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = payload.decode("cp1252")
        except UnicodeDecodeError as exc:
            raise DocumentProcessingError("The text document could not be decoded.") from exc
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def _extract_csv(payload: bytes) -> str:
    text = _decode_text(payload)
    try:
        rows = list(csv.reader(io.StringIO(text), strict=True))
    except csv.Error as exc:
        raise DocumentProcessingError("The CSV file could not be read.") from exc
    if not rows:
        return ""
    headers = [value.strip() or f"Column {index + 1}" for index, value in enumerate(rows[0])]
    readable_rows = []
    for row_number, row in enumerate(rows[1:], start=1):
        fields = [
            f"{headers[index]}: {value.strip()}"
            for index, value in enumerate(row)
            if value.strip()
        ]
        if fields:
            readable_rows.append(f"Record {row_number}: " + "; ".join(fields))
    if len(rows) == 1 and any(value.strip() for value in rows[0]):
        return "CSV columns: " + ", ".join(headers)
    return "\n".join(readable_rows).strip()


def extract_document_text(filename: str, payload: bytes) -> tuple[str, str]:
    safe_name = _safe_filename(filename)
    extension = Path(safe_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise DocumentProcessingError("Only TXT, CSV, and PDF documents are supported.")
    if not payload:
        raise DocumentProcessingError("The uploaded document is empty.")
    if len(payload) > MAX_UPLOAD_BYTES:
        raise DocumentProcessingError("The document exceeds the 5 MB upload limit.")

    if extension == ".pdf":
        if not payload.startswith(b"%PDF-"):
            raise DocumentProcessingError("The file does not appear to be a valid PDF.")
        try:
            reader = PdfReader(io.BytesIO(payload), strict=True)
            extracted = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except Exception as exc:
            LOGGER.info("Rejected an unreadable PDF document: %s", safe_name)
            raise DocumentProcessingError("The PDF could not be read. Try exporting it again.") from exc
        content_type = "application/pdf"
    elif extension == ".csv":
        extracted = _extract_csv(payload)
        content_type = "text/csv"
    else:
        extracted = _decode_text(payload)
        content_type = "text/plain"

    if not extracted:
        raise DocumentProcessingError("No readable text was found in the document.")
    return extracted, content_type


def extract_memory_candidates(text: str) -> tuple[str | None, list[dict[str, str]]]:
    customer_match = re.search(
        r"^\s*Customer\s+ID\s*:\s*([A-Za-z0-9_-]+)\s*$",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    customer_id = customer_match.group(1).upper() if customer_match else None
    candidates = []
    for line in text.splitlines():
        match = re.match(r"^\s*([A-Za-z]+)\s*:\s*(.+?)\s*$", line)
        if not match:
            continue
        category = MEMORY_LABELS.get(match.group(1).lower())
        content = match.group(2).strip()
        if category and content:
            title = content[:84].rstrip(" .")
            candidates.append(
                {"category": category, "title": title, "content": content}
            )
    return customer_id, candidates


def _insert_memory_candidates(
    connection: sqlite3.Connection,
    customer_id: str | None,
    candidates: list[dict[str, str]],
    source_document_id: int,
) -> int:
    if not customer_id or not candidates:
        return 0
    customer = connection.execute(
        "SELECT 1 FROM customers WHERE customer_id = ?", (customer_id,)
    ).fetchone()
    if not customer:
        return 0
    saved = 0
    for candidate in candidates:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO memories
                (customer_id, category, title, content, source_document_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                candidate["category"],
                candidate["title"],
                candidate["content"],
                source_document_id,
            ),
        )
        saved += cursor.rowcount
    return saved


def save_memory_candidates(
    customer_id: str | None,
    candidates: list[dict[str, str]],
    source_document_id: int,
) -> int:
    with connect() as connection:
        return _insert_memory_candidates(
            connection, customer_id, candidates, source_document_id
        )


def store_document(
    filename: str,
    payload: bytes,
    customer_id: str | None = None,
) -> tuple[dict, bool]:
    safe_name = _safe_filename(filename)
    extracted_text, content_type = extract_document_text(safe_name, payload)
    digest = hashlib.sha256(payload).hexdigest()

    with connect() as connection:
        existing = connection.execute(
            "SELECT * FROM documents WHERE sha256 = ?", (digest,)
        ).fetchone()
        if existing:
            return dict(existing), False
        if customer_id:
            customer_exists = connection.execute(
                "SELECT 1 FROM customers WHERE customer_id = ?", (customer_id,)
            ).fetchone()
            if not customer_exists:
                raise DocumentProcessingError("Select an existing customer for this document.")

    inferred_customer_id, candidates = extract_memory_candidates(extracted_text)
    if customer_id and inferred_customer_id and customer_id != inferred_customer_id:
        raise DocumentProcessingError(
            "The selected customer does not match the customer ID in this document."
        )
    memory_customer_id = customer_id or inferred_customer_id
    extension = Path(safe_name).suffix.lower()
    stored_name = f"{uuid.uuid4().hex}{extension}"
    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    stored_path = UPLOAD_DIRECTORY / stored_name
    stored_path.write_bytes(payload)

    try:
        with connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO documents
                    (customer_id, filename, stored_name, content_type, size_bytes, sha256, extracted_text)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    memory_customer_id,
                    safe_name,
                    stored_name,
                    content_type,
                    len(payload),
                    digest,
                    extracted_text,
                ),
            )
            document_id = cursor.lastrowid
            _insert_memory_candidates(
                connection, memory_customer_id, candidates, document_id
            )
            document = connection.execute(
                "SELECT * FROM documents WHERE document_id = ?", (document_id,)
            ).fetchone()
        return dict(document), True
    except Exception:
        stored_path.unlink(missing_ok=True)
        raise


def import_sample_documents() -> dict[str, int]:
    results = {"imported": 0, "duplicates": 0, "skipped": 0}
    if not SAMPLE_DOCUMENT_DIRECTORY.is_dir():
        return results
    for path in sorted(SAMPLE_DOCUMENT_DIRECTORY.iterdir()):
        if not path.is_file() or path.suffix.lower() not in ALLOWED_EXTENSIONS:
            continue
        try:
            _, created = store_document(path.name, path.read_bytes())
            results["imported" if created else "duplicates"] += 1
        except (OSError, DocumentProcessingError) as exc:
            LOGGER.warning("Skipping sample document %s: %s", path.name, exc)
            results["skipped"] += 1
    return results


def remove_stored_document(stored_name: str) -> None:
    if not stored_name or Path(stored_name).name != stored_name:
        return
    upload_root = UPLOAD_DIRECTORY.resolve()
    stored_path = (upload_root / stored_name).resolve()
    if stored_path.parent == upload_root:
        stored_path.unlink(missing_ok=True)


def list_documents(customer_id: str | None = None, limit: int = 100) -> list[dict]:
    query = "SELECT * FROM documents"
    parameters: list = []
    if customer_id:
        query += " WHERE customer_id = ?"
        parameters.append(customer_id)
    query += " ORDER BY document_id DESC LIMIT ?"
    parameters.append(limit)
    with connect() as connection:
        rows = connection.execute(query, parameters).fetchall()
    return [
        {key: value for key, value in dict(row).items() if key != "extracted_text"}
        for row in rows
    ]


def search_documents(
    query: str, customer_id: str | None = None
) -> list[dict]:
    sql = """
        SELECT document_id, customer_id, filename, content_type, size_bytes, created_at,
               substr(extracted_text, max(instr(lower(extracted_text), lower(?)) - 80, 1), 240)
                   AS excerpt
        FROM documents WHERE instr(lower(extracted_text), lower(?)) > 0
    """
    parameters: list = [query.strip(), query.strip()]
    if customer_id:
        sql += " AND customer_id = ?"
        parameters.append(customer_id)
    sql += " ORDER BY document_id DESC"
    with connect() as connection:
        rows = connection.execute(sql, parameters).fetchall()
    return [dict(row) for row in rows]


def get_document(document_id: int) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM documents WHERE document_id = ?", (document_id,)
        ).fetchone()
    return dict(row) if row else None


def delete_document(document_id: int) -> bool:
    with connect() as connection:
        row = connection.execute(
            "SELECT stored_name FROM documents WHERE document_id = ?", (document_id,)
        ).fetchone()
        if row is None:
            return False
        connection.execute("DELETE FROM documents WHERE document_id = ?", (document_id,))
    remove_stored_document(row["stored_name"])
    return True


def relevant_documents(customer_id: str, message: str, limit: int = 3) -> list[dict]:
    tokens = {
        token for token in re.findall(r"[a-z0-9]+", message.lower()) if len(token) > 2
    }
    if not tokens:
        return []
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT document_id, filename, extracted_text
            FROM documents
            WHERE customer_id = ?
            ORDER BY document_id DESC
            LIMIT 50
            """,
            (customer_id,),
        ).fetchall()
    ranked = []
    for row in rows:
        content = row["extracted_text"]
        searchable = f'{row["filename"]} {content}'.lower()
        score = sum(token in searchable for token in tokens)
        if score:
            ranked.append(
                (
                    score,
                    {
                        "document_id": row["document_id"],
                        "filename": row["filename"],
                        "content": content[:1200],
                    },
                )
            )
    ranked.sort(key=lambda result: result[0], reverse=True)
    return [document for _, document in ranked[:limit]]

