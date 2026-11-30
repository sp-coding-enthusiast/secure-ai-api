from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, status
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    RateLimitError,
)

from app.ai_service import AIService
from app.config import get_settings
from app.schemas import (
    AnswerResponse,
    DocumentQuestionRequest,
    QuestionRequest,
)
from app.security import require_demo_token


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    service = AIService(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
    )
    app.state.ai_service = service
    try:
        yield
    finally:
        await service.close()


app = FastAPI(
    title="Secure AI API",
    description="A learning project for building an AI API with FastAPI.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post(
    "/ask-with-document",
    response_model=AnswerResponse,
    dependencies=[Depends(require_demo_token)],
)
async def ask_with_document(
    payload: DocumentQuestionRequest,
    request: Request,
):
    service: AIService = request.app.state.ai_service

    try:
        answer = await service.generate_answer_with_document(
            question=payload.question,
            document_content=payload.document_content,
        )
        return AnswerResponse(answer=answer)

    except RateLimitError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is temporarily busy. Try again later.",
        )
    except (APITimeoutError, APIConnectionError):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is temporarily unavailable.",
        )
    except APIStatusError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider could not complete the request.",
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred.",
        )


@app.post(
    "/ask",
    response_model=AnswerResponse,
    dependencies=[Depends(require_demo_token)],
)
async def ask_question(
    payload: QuestionRequest,
    request: Request,
):
    service: AIService = request.app.state.ai_service

    try:
        answer = await service.generate_answer(payload.question)
        return AnswerResponse(answer=answer)

    except RateLimitError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is temporarily busy. Try again later.",
        )
    except (APITimeoutError, APIConnectionError):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is temporarily unavailable.",
        )
    except APIStatusError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider could not complete the request.",
        )
    except Exception:
        # Replace with structured, redacted logging in the next iteration.
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred.",
        )
