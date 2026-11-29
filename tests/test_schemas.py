import pytest
from pydantic import ValidationError

from app.schemas import QuestionRequest


def test_question_accepts_valid_input():
    request = QuestionRequest(question="Explain RAG")
    assert request.question == "Explain RAG"


@pytest.mark.parametrize("question", ["", "a", "  "])
def test_question_rejects_too_short_input(question):
    with pytest.raises(ValidationError):
        QuestionRequest(question=question)


def test_question_rejects_oversized_input():
    with pytest.raises(ValidationError):
        QuestionRequest(question="x" * 2001)
