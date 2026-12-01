
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, status
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    RateLimitError,
)

from app.ai_service import AIService
from app.authorization import filter_authorized_documents
from app.config import get_settings
from app.document_store import get_all_documents
from app.schemas import (
    AnswerResponse,
    DocumentQuestionRequest,
    QuestionRequest,
    SecureQuestionRequest,
)
from app.security import (
    DemoUser,
    get_current_user,
    require_demo_token,
)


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
    "/secure-ask",
    response_model=AnswerResponse,
)
async def secure_ask(
    payload: SecureQuestionRequest,
    request: Request,
    user: DemoUser = Depends(get_current_user),
):
    # 1. Retrieve the document catalogue.
    documents = get_all_documents()

    # 2. Apply authorization before selecting document content.
    authorized_documents = filter_authorized_documents(
        user,
        documents,
    )

    # 3. Simple keyword matching for this learning exercise.
    # This is NOT semantic/vector retrieval.
    question_words = {
        word.lower().strip(".,?!")
        for word in payload.question.split()
        if len(word) > 2
    }

    matching_documents = [
        document
        for document in authorized_documents
        if any(
            word in (
                document.title + " " + document.content
            ).lower()
            for word in question_words
        )
    ]

    if not matching_documents:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No accessible matching documents found.",
        )

    # 4. Only authorized document content reaches the LLM.
    context = "\n\n".join(
        document.content
        for document in matching_documents
    )

    service: AIService = request.app.state.ai_service

    try:
        answer = await service.generate_answer_with_document(
            question=payload.question,
            document_content=context,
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
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred.",
        )
