import pytest
from fastapi.testclient import TestClient

from backend.app import config
from backend.app.database import db
from backend.app.main import app
from backend.app.services import chat_service, document_service


@pytest.fixture
def client(tmp_path, monkeypatch):
    database = tmp_path / "recallx-test.sqlite3"
    monkeypatch.setattr(config, "DATABASE_PATH", database)
    monkeypatch.setattr(document_service, "UPLOAD_DIRECTORY", tmp_path / "uploads")
    with TestClient(app) as test_client:
        yield test_client


def _pdf_with_text(text: str) -> bytes:
    safe_text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 50 750 Td ({safe_text}) Tj ET".encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n"
        + stream + b"\nendstream",
    ]
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode("ascii"))
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(output)


def test_health_and_database_initialization(client):
    assert client.get("/health").json()["status"] == "ok"
    with db.connect() as connection:
        table_names = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
    assert {
        "customers",
        "documents",
        "memories",
        "conversations",
        "support_tickets",
        "feedback",
    }.issubset(table_names)
    assert len(client.get("/documents").json()) == 5


def test_txt_upload_extraction_search_and_duplicate_prevention(client):
    text = (
        "Customer ID: RX-1042\nPreference: The customer likes clear status notes.\n"
        "Topic: Delivery timeline"
    )
    upload = ("timeline.txt", text.encode("utf-8"), "text/plain")
    first = client.post("/documents/upload", files={"file": upload})
    assert first.status_code == 200
    result = first.json()
    assert "Preference: The customer likes clear status notes." in result["extracted_text"]

    duplicate = client.post(
        "/documents/upload",
        files={"file": ("renamed.txt", text.encode("utf-8"), "text/plain")},
    )
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert client.get("/documents").json()[0]["document_id"] == result["document_id"]

    matches = client.get("/documents/search", params={"q": "status notes"}).json()
    assert any(item["document_id"] == result["document_id"] for item in matches)
    detail = client.get(f'/documents/{result["document_id"]}').json()
    assert detail["filename"] == "timeline.txt"


def test_csv_and_pdf_extraction(client):
    csv_response = client.post(
        "/documents/upload",
        files={
            "file": (
                "customer-topics.csv",
                b"Customer,Topic\nMaya Chen,Onboarding milestones\n",
                "text/csv",
            )
        },
    )
    assert csv_response.status_code == 200
    assert "Onboarding milestones" in csv_response.json()["extracted_text"]

    pdf_response = client.post(
        "/documents/upload",
        files={
            "file": (
                "maya-notes.pdf",
                _pdf_with_text("Maya prefers clear timelines"),
                "application/pdf",
            )
        },
    )
    assert pdf_response.status_code == 200
    assert "clear timelines" in pdf_response.json()["extracted_text"]


def test_invalid_empty_oversized_and_unsafe_filename_documents(client):
    empty = client.post(
        "/documents/upload",
        files={"file": ("empty.txt", b"", "text/plain")},
    )
    assert empty.status_code == 400
    unsupported = client.post(
        "/documents/upload",
        files={"file": ("notes.exe", b"no", "application/octet-stream")},
    )
    assert unsupported.status_code == 400
    oversized = client.post(
        "/documents/upload",
        files={
            "file": (
                "large.txt",
                b"x" * (document_service.MAX_UPLOAD_BYTES + 1),
                "text/plain",
            )
        },
    )
    assert oversized.status_code == 413
    uploaded = client.post(
        "/documents/upload",
        files={"file": ("..\\outside.txt", b"safe text", "text/plain")},
    )
    assert uploaded.status_code == 200
    assert uploaded.json()["filename"] == "outside.txt"


def test_document_delete_removes_stored_copy_but_not_source_sample(client):
    documents = client.get("/documents").json()
    sample_doc = documents[0]
    before = set(document_service.UPLOAD_DIRECTORY.iterdir())
    assert before
    assert client.delete(f'/documents/{sample_doc["document_id"]}').status_code == 204
    assert len(set(document_service.UPLOAD_DIRECTORY.iterdir())) == len(before) - 1
    assert len(client.get("/documents").json()) == 4
    assert document_service.SAMPLE_DOCUMENT_DIRECTORY.exists()


def test_customer_create_retrieve_update_and_missing_customer(client):
    created = client.post(
        "/customers",
        json={
            "name": "Demo Customer",
            "email": "demo@example.invalid",
            "company": "Fictional Co",
            "preferences": ["Email updates"],
        },
    )
    assert created.status_code == 201
    customer_id = created.json()["customer_id"]
    assert client.get(f"/customers/{customer_id}").json()["name"] == "Demo Customer"
    updated = client.put(
        f"/customers/{customer_id}",
        json={"company": "Updated Fictional Co"},
    )
    assert updated.json()["company"] == "Updated Fictional Co"
    assert client.get("/customers/RX-MISSING").status_code == 404


def test_memories_are_customer_scoped_searchable_and_deletable(client):
    maya = client.post(
        "/memories",
        json={
            "customer_id": "RX-1042",
            "category": "Preference",
            "title": "Prefers morning notes",
            "content": "Maya prefers concise updates before noon.",
        },
    )
    jordan = client.post(
        "/memories",
        json={
            "customer_id": "RX-2087",
            "category": "Interest",
            "title": "Interested in reports",
            "content": "Jordan wants a short report walkthrough.",
        },
    )
    assert maya.status_code == jordan.status_code == 201
    maya_id = maya.json()["memory_id"]
    assert all(
        item["customer_id"] == "RX-1042"
        for item in client.get("/customers/RX-1042/memories").json()
    )
    assert client.get(
        "/customers/RX-1042/memories", params={"q": "morning"}
    ).json()[0]["memory_id"] == maya_id
    assert client.get(
        "/customers/RX-2087/memories", params={"q": "morning"}
    ).json() == []
    assert any(
        item["customer_id"] == "RX-2087"
        for item in client.get("/memories/search", params={"q": "report"}).json()
    )
    assert client.delete(f"/memories/{maya_id}").status_code == 204
    assert client.delete(f"/memories/{maya_id}").status_code == 404


def test_labeled_document_import_creates_customer_memory(client):
    upload = client.post(
        "/documents/upload",
        files={
            "file": (
                "labeled-note.txt",
                (
                    b"Customer ID: RX-3195\n"
                    b"Interest: Priya is interested in accessible reports.\n"
                    b"Preference: Priya likes concise release notes."
                ),
                "text/plain",
            )
        },
    )
    assert upload.status_code == 200
    memories = client.get("/customers/RX-3195/memories").json()
    assert any("accessible reports" in item["content"] for item in memories)
    assert not any(
        "accessible reports" in item["content"]
        for item in client.get("/customers/RX-1042/memories").json()
    )


def test_chat_saves_demo_response_and_customer_conversations_stay_separate(client):
    response = client.post(
        "/chat",
        json={"customer_id": "RX-1042", "message": "What do you remember about timelines?"},
    )
    assert response.status_code == 200
    assert response.json()["response"].startswith("Demo response:")
    assert "not a real AI response" in response.json()["response"]
    maya = client.get("/customers/RX-1042/conversations").json()
    jordan = client.get("/customers/RX-2087/conversations").json()
    assert maya["conversation_count"] == 4
    assert jordan["conversation_count"] == 3
    assert all(item["customer_id"] == "RX-1042" for item in maya["messages"])
    assert client.delete("/customers/RX-1042/conversations").status_code == 204
    assert client.get("/customers/RX-1042/conversations").json()["messages"] == []
    assert client.get("/customers/RX-2087/conversations").json()["messages"]


def test_chat_validates_customer_and_blank_message(client):
    assert client.post(
        "/chat",
        json={"customer_id": "RX-MISSING", "message": "Hello"},
    ).status_code == 404
    assert client.post(
        "/chat",
        json={"customer_id": "RX-1042", "message": "   "},
    ).status_code == 422


def test_chat_consent_prevents_provider_call(client, monkeypatch):
    def provider_must_not_run(_messages):
        raise AssertionError("The provider must not receive customer context without consent.")

    monkeypatch.setattr(chat_service.grok_client, "generate_response", provider_must_not_run)
    response = client.post(
        "/chat",
        json={
            "customer_id": "RX-1042",
            "message": "Can you help me?",
            "allow_grok": False,
        },
    )
    assert response.status_code == 200
    assert response.json()["provider"] == "demo"
    assert "consent is disabled" in response.json()["warning"]


def test_analytics_returns_database_counts_and_feedback(client):
    result = client.get("/analytics/overview")
    assert result.status_code == 200
    overview = result.json()
    assert overview["customers"] == 3
    assert overview["documents"] == 5
    assert overview["conversations"] == 9
    assert overview["memories"] >= 6
    assert overview["feedback"]["count"] == 9
    assert overview["analytics_mode"] == "rule-based demo analytics"
    assert overview["customer_interactions"]


def test_feedback_and_confirmed_demo_reset(client):
    feedback = client.post(
        "/feedback",
        json={
            "customer_id": "RX-1042",
            "rating": 5,
            "sentiment": "Positive",
            "comment": "Helpful fictional interaction",
        },
    )
    assert feedback.status_code == 201
    assert client.post("/admin/reset-demo-data", json={"confirm": False}).status_code == 400
    reset = client.post("/admin/reset-demo-data", json={"confirm": True})
    assert reset.status_code == 200
    assert reset.json()["sample_documents"]["imported"] == 5
    overview = client.get("/analytics/overview").json()
    assert overview["documents"] == 5
    assert overview["customers"] == 3
    assert overview["conversations"] == 9


def test_database_records_survive_backend_restart(tmp_path, monkeypatch):
    database = tmp_path / "persistent-test.sqlite3"
    monkeypatch.setattr(config, "DATABASE_PATH", database)
    monkeypatch.setattr(document_service, "UPLOAD_DIRECTORY", tmp_path / "uploads")

    with TestClient(app) as first_run:
        created = first_run.post(
            "/customers",
            json={"name": "Persistent Demo Customer"},
        ).json()
        customer_id = created["customer_id"]
        first_run.post(
            "/chat",
            json={"customer_id": customer_id, "message": "Tell me about a product."},
        ).raise_for_status()

    with TestClient(app) as restarted:
        assert restarted.get(f"/customers/{customer_id}").json()["name"] == "Persistent Demo Customer"
        history = restarted.get(f"/customers/{customer_id}/conversations").json()
        assert history["conversation_count"] == 1
        assert len(restarted.get("/documents").json()) == 5
