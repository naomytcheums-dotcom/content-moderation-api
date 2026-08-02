# Content Moderation API

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat&logo=pydantic&logoColor=white)
![OpenAI SDK](https://img.shields.io/badge/OpenAI_SDK-412991?style=flat&logo=openai&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?style=flat&logo=render&logoColor=white)

A small, focused REST API: send a piece of text, get back a moderation verdict — per-category scores, an overall flagged/not-flagged decision, and a severity level. Built as a standalone backend service — no frontend, no database.

## Endpoint

### `POST /api/moderate`

**Headers**
- `X-API-Key` — required only if `API_ACCESS_KEY` is set on the server

**Body**
```json
{ "text": "the content to check" }
```

**Response**
```json
{
  "flagged": true,
  "categories": {
    "hate_speech": 0.1,
    "violence": 0.72,
    "sexual_content": 0.0,
    "harassment": 0.2,
    "self_harm": 0.0,
    "spam": 0.0
  },
  "flagged_categories": ["violence"],
  "severity": "medium",
  "explanation": "The text contains explicit threats of physical harm."
}
```

Each category is scored 0.0-1.0. A category counts as flagged at 0.5 or above. `severity` is `none`, `low`, `medium`, or `high`, based on the highest category score.

**Errors**
- `422` — missing or empty `text`
- `401` — missing or invalid `X-API-Key` (only if access control is enabled)
- `502` — the LLM request failed (quota, network, misconfigured key) — the response includes a clean, truncated reason

### `GET /api/health`

Returns `{"status": "ok"}`. Useful for uptime checks.

### `GET /docs`

Interactive Swagger UI — try the API directly from your browser.

## Live demo

- API: https://content-moderation-api-t7xy.onrender.com
- Interactive docs: https://content-moderation-api-t7xy.onrender.com/docs

## Example

```bash
curl -X POST https://content-moderation-api-t7xy.onrender.com/api/moderate \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key-if-set" \
  -d '{"text": "the content to check"}'
```

## Tech stack

FastAPI, Pydantic, OpenAI-compatible LLM client (works with OpenAI, Google Gemini, Groq, or any OpenAI-compatible endpoint).

## Running locally

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # fill in your own LLM key
uvicorn app.main:app --reload --port 8099
```

Then open `http://localhost:8099/docs` to try it interactively.

## Deploying

**Render:**
- New Web Service, root directory: repo root (no subfolder)
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Environment variables: `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`, `API_ACCESS_KEY` (optional), `CORS_ORIGINS`

No frontend, no database — this is a pure backend API, deployable on its own.

## Status

This is an MVP built for portfolio purposes. It requires your own LLM API key — no credentials are shared or included. `API_ACCESS_KEY` is optional; leave it empty for an open demo, or set it to require callers to authenticate. Scores come from an LLM classifier, not a purpose-trained moderation model — treat this as a first-pass filter, not a sole source of truth for high-stakes moderation decisions.
