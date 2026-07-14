# Contract & SOW Risk Analyzer Backend

This backend provides the application skeleton for an AI-powered contract and statement-of-work risk analysis platform.

## Architecture

The project follows a layered and modular architecture to support future growth without coupling components too tightly.

- app/api: HTTP layer, route registration, and dependencies
- app/core: application configuration, logging, and shared constants
- app/database: database session and persistence abstractions
- app/schemas: request and response validation models
- app/services: orchestration of use cases
- app/parsers: document parsing and extraction responsibilities
- app/graph: graph construction and analysis logic
- app/rules: validation and risk evaluation rules
- app/retrieval: retrieval, embeddings, and vector search integration
- app/llm: LLM prompts, chains, and verification flows
- app/audit: auditable analysis artifacts and traceability
- app/utils: shared utilities and helpers

## Running the application

From the backend directory, run:

```bash
uvicorn app.main:app --reload
```

## Environment configuration

Copy .env.example to .env and adjust the values as needed.
