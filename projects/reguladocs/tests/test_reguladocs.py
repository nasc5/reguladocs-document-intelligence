import os
import tempfile
import uuid

import fitz
from fastapi.testclient import TestClient

os.environ["REGULADOCS_DB"] = f"{tempfile.gettempdir()}/reguladocs-test-{uuid.uuid4().hex}.sqlite3"
os.environ["REGULADOCS_API_KEY"] = "test-secret"

from projects.reguladocs.app.main import app, connect


def pdf_bytes(text):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    raw = doc.tobytes()
    doc.close()
    return raw


def test_health():
    with TestClient(app) as client:
        assert client.get("/health").json()["status"] == "ok"


def test_upload_search_and_duplicate():
    raw = pdf_bytes("A geração distribuída solar depende de conexão e potência instalada.")
    with TestClient(app) as client:
        r = client.post(
            "/documents",
            headers={"x-api-key": "test-secret"},
            files={"file": ("norma.pdf", raw, "application/pdf")},
        )
        assert r.status_code == 200, r.text
        doc_id = r.json()["document_id"]
        s = client.post(
            "/search",
            headers={"x-api-key": "test-secret"},
            json={"query": "geração distribuída solar"},
        )
        assert s.status_code == 200 and s.json()["results"][0]["document_id"] == doc_id
        a = client.post(
            "/answer",
            headers={"x-api-key": "test-secret"},
            json={"query": "geração distribuída solar"},
        )
        assert a.status_code == 200 and a.json()["mode"] == "evidence_only"
        dup = client.post(
            "/documents",
            headers={"x-api-key": "test-secret"},
            files={"file": ("norma.pdf", raw, "application/pdf")},
        )
        assert dup.status_code == 409


def test_reject_non_pdf_and_auth():
    with TestClient(app) as client:
        bad = client.post(
            "/documents",
            headers={"x-api-key": "test-secret"},
            files={"file": ("x.pdf", b"not pdf", "application/pdf")},
        )
        assert bad.status_code == 415
        noauth = client.post(
            "/documents", files={"file": ("x.pdf", b"%PDF-1.4", "application/pdf")}
        )
        assert noauth.status_code == 401


def test_read_endpoints_require_auth():
    with TestClient(app) as client:
        assert client.post("/search", json={"query": "regulatory document"}).status_code == 401
        assert client.get("/documents").status_code == 401
        assert client.post("/answer", json={"query": "regulatory document"}).status_code == 401


def test_readiness_checks_storage():
    with TestClient(app) as client:
        assert client.get("/ready").status_code == 200


def test_document_listing_pagination():
    # Isolate this test from documents created by earlier tests.
    with connect() as con:
        con.execute("DELETE FROM chunks")
        con.execute("DELETE FROM documents")

    with TestClient(app) as client:
        for i in range(3):
            payload = pdf_bytes(f"Documento número {i} com conteúdo técnico distinto.")
            response = client.post(
                "/documents",
                headers={"x-api-key": "test-secret"},
                files={"file": (f"doc-{i}.pdf", payload, "application/pdf")},
            )
            assert response.status_code == 200, response.text

        first = client.get(
            "/documents?limit=2&offset=0", headers={"x-api-key": "test-secret"}
        )
        second = client.get(
            "/documents?limit=2&offset=2", headers={"x-api-key": "test-secret"}
        )
        assert first.status_code == 200 and second.status_code == 200
        assert len(first.json()["items"]) == 2
        assert len(second.json()["items"]) == 1
        assert first.json()["pagination"]["total"] == 3
        assert first.json()["pagination"]["has_more"] is True
        assert second.json()["pagination"]["has_more"] is False
