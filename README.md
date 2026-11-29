
# Secure AI API

A hands-on Python and FastAPI project for building AI-powered applications with LLM integration, authentication, request validation, error handling, and automated testing.

This project is part of **Beyond Code – Engineering Scalable AI Systems**.

> Think Beyond Code. Build Beyond Limits.

## Project Overview

The Secure AI API provides an endpoint that accepts a user question, validates the request, verifies authentication, invokes an LLM, and returns an AI-generated response.

### Architecture

```text
Client
  |
  v
FastAPI Application
  |
  v
Bearer Token Authentication
  |
  v
Pydantic Request Validation
  |
  v
AI Service Layer
  |
  v
LLM Provider
  |
  v
JSON Response
```

## Technology Stack

- Python
- FastAPI
- Pydantic
- OpenAI Python SDK
- pytest
- Uvicorn

## Project Structure

```text
secure-ai-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── ai_service.py
│   ├── config.py
│   ├── schemas.py
│   └── security.py
│
├── tests/
│   ├── test_api.py
│   └── test_schemas.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- An API key for the configured LLM provider
- A model available to your API account

### 1. Clone the repository

```bash
git clone https://github.com/sp-coding-enthusiast/secure-ai-api.git
cd secure-ai-api
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`.

Configure:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=your_available_model
DEMO_API_TOKEN=your_long_random_secret
```

Never commit `.env` or expose API credentials in frontend code.

### 5. Start the application

```bash
uvicorn app.main:app --reload
```

Open Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /ask | Submit a question to the AI service |

### Example request

```json
{
  "question": "What is Artificial Intelligence?"
}
```

Include the bearer token in the Authorization header:

```text
Authorization: Bearer your_demo_token
```

### Example response

```json
{
  "answer": "Artificial Intelligence refers to..."
}
```

The generated answer depends on the configured model.

## Running Automated Tests

Execute:

```bash
pytest -v
```

### Current test results

The initial project test run completed successfully:

**10 tests passed.**

Test coverage includes:

- Health endpoint
- Valid authentication
- Missing authentication token
- Invalid authentication token
- Request validation
- Question length constraints

API tests use a mocked AI service to avoid making real LLM calls during automated testing.

## Security Considerations

This is an educational project and is not yet a production-ready enterprise AI platform.

The current authentication mechanism uses a shared demonstration bearer token.

Before production deployment, consider:

- Enterprise identity integration
- JWT signature and claims validation
- Role- and scope-based authorization
- User and tenant-level rate limiting
- Input and output security controls
- Secrets management
- Structured logging and monitoring
- Distributed rate limiting
- Integration and load testing

## Development Roadmap

### Phase 1 — Working AI API

- FastAPI application
- LLM integration
- Request validation
- Demonstration bearer authentication
- Error handling
- Automated tests

### Phase 2 — Production Readiness

- Rate limiting
- Enterprise authentication with JWT and Azure Entra ID
- Secure input and output handling
- Logging and monitoring
- Scalability and cost management

### Future Enhancements

- Retrieval-Augmented Generation (RAG)
- Vector search
- Document-level authorization
- Prompt injection defenses
- Agentic AI integration

## Beyond Code

This repository accompanies the practical engineering articles published under:

**Beyond Code – Engineering Scalable AI Systems**

Think Beyond Code. Build Beyond Limits.

GitHub: https://github.com/sp-coding-enthusiast/secure-ai-api
