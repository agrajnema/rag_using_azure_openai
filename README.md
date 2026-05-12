# Knowledge Bot API

FastAPI service that uses:
- Azure AI Search to retrieve relevant knowledge chunks.
- Azure OpenAI to generate a grounded answer from retrieved content.

It exposes one endpoint intended for chatbot/client integration.

## What This Project Does

1. Receives a user query.
2. Runs search against your Azure AI Search index.
3. Builds a prompt from retrieved chunks.
4. Calls Azure OpenAI Chat Completions.
5. Returns answer text, source text, and a handoff signal.

## Tech Stack

- Python
- FastAPI
- Azure AI Search SDK (`azure-search-documents`)
- Azure OpenAI SDK (`openai`)
- Uvicorn

## Project Structure

- `main.py`: API application, search + answer generation pipeline.
- `requirements.txt`: Python dependencies.

## Prerequisites

- Python 3.10+
- Azure AI Search service and index
- Azure OpenAI resource with a deployed chat model

## Environment Variables

Create a `.env` file in the project root with:

```env
AZURE_SEARCH_ENDPOINT=https://<your-search-service>.search.windows.net
AZURE_SEARCH_KEY=<your-search-admin-or-query-key>
AZURE_SEARCH_INDEX=<your-index-name>

AZURE_OPENAI_ENDPOINT=https://<your-openai-resource>.openai.azure.com
AZURE_OPENAI_KEY=<your-openai-key>
AZURE_OPENAI_DEPLOYMENT=<your-deployment-name>
AZURE_OPENAI_VERSION=<api-version>
```

## Install

```bash
pip install -r requirements.txt
```

## Run Locally

```bash
uvicorn main:app --reload
```

Server starts at:
- `http://127.0.0.1:8000`

## API Endpoint

### `POST /search/answer`

Request body:

```json
{
	"query": "How do I reset my password?"
}
```

Typical response shape:

```json
{
	"answerText": "...",
	"sourcesText": "Sources:\n- ...",
	"handoff": false
}
```

When confidence/content is low, it can return a handoff response.

## Notes

- The search index is expected to have fields used by the app: `content`, `title`, and `url`.
- Prompt grounding is done in application code (not in Foundry Agent orchestration yet).

## Next Improvements

- Standardize response contract for all branches.
- Add structured logging and error handling.
- Add auth for production use.
- Optionally refactor into a thin proxy for Azure AI Foundry Agent (if Foundry Agent becomes source of truth).
