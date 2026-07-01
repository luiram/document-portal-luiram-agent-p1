import re

from fastapi.testclient import TestClient

from api.main import app
from utils.file_io import generate_session_id

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "Document Portal" in response.text
    assert "Document Analysis" in response.text
    assert "Document Compare" in response.text
    assert "Doc Chat" in response.text


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "document-portal"}


def test_generate_session_id_format():
    session_id = generate_session_id()
    assert session_id.startswith("session_")
    assert re.match(r"session_\d{8}_\d{6}_[0-9a-f]{8}$", session_id)
