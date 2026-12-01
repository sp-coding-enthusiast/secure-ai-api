
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class DocumentQuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    document_content: str = Field(min_length=10, max_length=5000)


class AnswerResponse(BaseModel):
    answer: str



class SecureQuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)