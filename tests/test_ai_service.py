
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.ai_service import AIService


@pytest.mark.asyncio
async def test_generate_answer_uses_security_instructions():
    service = AIService(
        api_key="test-key",
        model="test-model",
    )

    mock_create = AsyncMock(
        return_value=SimpleNamespace(
            output_text="RAG retrieves relevant information."
        )
    )

    service.client.responses.create = mock_create

    answer = await service.generate_answer(
        "Explain RAG in simple terms."
    )

    assert answer == "RAG retrieves relevant information."

    call_args = mock_create.await_args.kwargs

    assert "untrusted input" in call_args["instructions"]
    assert call_args["model"] == "test-model"
    assert call_args["max_output_tokens"] == 500

    user_input = call_args["input"]
    submitted_text = user_input[0]["content"][0]["text"]

    assert "<user_question>" in submitted_text
    assert "Explain RAG in simple terms." in submitted_text

    await service.close()


@pytest.mark.asyncio
async def test_generate_answer_rejects_empty_response():
    service = AIService(
        api_key="test-key",
        model="test-model",
    )

    service.client.responses.create = AsyncMock(
        return_value=SimpleNamespace(output_text=" ")
    )

    with pytest.raises(RuntimeError, match="empty response"):
        await service.generate_answer("Explain RAG")

    await service.close()
