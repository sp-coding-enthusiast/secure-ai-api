
import pytest
from fastapi.testclient import TestClient

import app.main as main_module
from app.config import get_settings




class FakeAIService:
    """Mock AI service so tests do not call the real LLM."""

    def __init__(self, api_key, model):
        self.call_count = 0
        self.document_calls = []

    async def generate_answer_with_document(
        self,
        question,
        document_content,
    ):
        self.call_count += 1
        self.document_calls.append(document_content)

        return (
            f"Test response for: {question}. "
            f"Document received: {document_content[:30]}"
        )

    async def generate_answer(self, question):
        self.call_count += 1
        return f"Test AI response for: {question}"

    async def close(self):
        pass




@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-api-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")

    monkeypatch.setenv("DEMO_API_TOKEN", "test-token-123")
    monkeypatch.setenv("OIL_TRADER_DEMO_TOKEN", "oil-trader-test-token")
    monkeypatch.setenv("HR_DEMO_TOKEN", "hr-test-token")

    get_settings.cache_clear()

    monkeypatch.setattr(
        main_module,
        "AIService",
        FakeAIService,
    )

    with TestClient(main_module.app) as test_client:
        yield test_client

    get_settings.cache_clear()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ask_with_document_and_valid_token(client):
    response = client.post(
        "/ask-with-document",
        headers={"Authorization": "Bearer test-token-123"},
        json={
            "question": "Summarize the Brent crude outlook.",
            "document_content": (
                "Brent crude prices are affected by supply "
                "constraints and geopolitical developments."
            ),
        },
    )

    assert response.status_code == 200
    assert "Test response" in response.json()["answer"]


def test_ask_with_document_without_token(client):
    response = client.post(
        "/ask-with-document",
        json={
            "question": "Summarize the Brent crude outlook.",
            "document_content": "This is a sample market report.",
        },
    )

    assert response.status_code == 401


def test_ask_with_document_missing_content(client):
    response = client.post(
        "/ask-with-document",
        headers={"Authorization": "Bearer test-token-123"},
        json={
            "question": "Summarize the Brent crude outlook.",
        },
    )

    assert response.status_code == 422


def test_ask_with_valid_token(client):
    response = client.post(
        "/ask",
        headers={"Authorization": "Bearer test-token-123"},
        json={"question": "What is AI?"},
    )

    assert response.status_code == 200
    assert "Test AI response" in response.json()["answer"]


def test_ask_without_token(client):
    response = client.post(
        "/ask",
        json={"question": "What is AI?"},
    )

    assert response.status_code == 401


def test_ask_with_invalid_token(client):
    response = client.post(
        "/ask",
        headers={"Authorization": "Bearer wrong-token"},
        json={"question": "What is AI?"},
    )

    assert response.status_code == 401


def test_ask_with_invalid_question(client):
    response = client.post(
        "/ask",
        headers={"Authorization": "Bearer test-token-123"},
        json={"question": "a"},
    )

    assert response.status_code == 422


# ------------------------------------------
# Secure RAG endpoint tests
# ------------------------------------------

def test_oil_trader_can_access_confidential_report(client):
    response = client.post(
        "/secure-ask",
        headers={
            "Authorization": "Bearer oil-trader-test-token"
        },
        json={
            "question": "Summarize the confidential oil price report."
        },
    )

    assert response.status_code == 200
    assert "Test response" in response.json()["answer"]

    ai_service = client.app.state.ai_service

    assert len(ai_service.document_calls) == 1

    received_content = ai_service.document_calls[0]

    assert "Brent crude prices" in received_content


def test_hr_cannot_access_confidential_oil_report(client):
    response = client.post(
        "/secure-ask",
        headers={
            "Authorization": "Bearer hr-test-token"
        },
        json={
            "question": "Summarize the confidential oil price report."
        },
    )

    assert response.status_code == 404

    ai_service = client.app.state.ai_service

    # Critical security assertion:
    # The LLM must never receive unauthorized document content.
    assert len(ai_service.document_calls) == 0


def test_secure_ask_without_token(client):
    response = client.post(
        "/secure-ask",
        json={
            "question": "Summarize the confidential oil price report."
        },
    )

    assert response.status_code == 401

    ai_service = client.app.state.ai_service
    assert len(ai_service.document_calls) == 0


def test_secure_ask_allows_authorized_oil_trader(client):
    response = client.post(
        "/secure-ask",
        headers={
            "Authorization": "Bearer oil-trader-test-token"
        },
        json={
            "question": "Summarize the Brent crude outlook."
        },
    )

    assert response.status_code == 200
    assert "Test response" in response.json()["answer"]

    ai_service = client.app.state.ai_service

    assert ai_service.call_count == 1
    assert len(ai_service.document_calls) == 1

    assert (
        "Brent crude prices increased"
        in ai_service.document_calls[0]
    )

def test_secure_ask_with_invalid_token(client):
    response = client.post(
        "/secure-ask",
        headers={
            "Authorization": "Bearer invalid-token"
        },
        json={
            "question": "Summarize the confidential oil price report."
        },
    )

    assert response.status_code == 401

    ai_service = client.app.state.ai_service
    assert len(ai_service.document_calls) == 0
