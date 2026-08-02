import json
import re

from app.config import settings
from app.services.llm_client import get_client

CATEGORIES = ["hate_speech", "violence", "sexual_content", "harassment", "self_harm", "spam"]

FLAG_THRESHOLD = 0.5

SYSTEM_PROMPT = """You are a content moderation classifier. Given a piece of text, \
score it from 0.0 to 1.0 on each of these categories: hate_speech, violence, \
sexual_content, harassment, self_harm, spam. A score of 0 means the category is \
entirely absent; 1 means the text is clearly and severely in that category. Also \
provide a one-sentence, neutral explanation of the scores.

Respond with ONLY valid JSON, no markdown fences, in this exact shape:
{
  "categories": {
    "hate_speech": 0.0,
    "violence": 0.0,
    "sexual_content": 0.0,
    "harassment": 0.0,
    "self_harm": 0.0,
    "spam": 0.0
  },
  "explanation": "..."
}"""


class ModerationError(Exception):
    pass


def _strip_code_fence(text: str) -> str:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return match.group(0) if match else text


def _as_float(value, default: float = 0.0) -> float:
    try:
        return max(0.0, min(1.0, float(value)))
    except (TypeError, ValueError):
        return default


def _severity(max_score: float) -> str:
    if max_score >= 0.85:
        return "high"
    if max_score >= 0.65:
        return "medium"
    if max_score >= FLAG_THRESHOLD:
        return "low"
    return "none"


def moderate_text(text: str) -> dict:
    client = get_client()
    try:
        completion = client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            temperature=0,
        )
    except Exception as exc:
        raise ModerationError(f"LLM request failed: {exc}") from exc

    raw = completion.choices[0].message.content or ""
    try:
        data = json.loads(_strip_code_fence(raw))
    except json.JSONDecodeError as exc:
        raise ModerationError(f"LLM returned invalid JSON: {raw[:200]}") from exc

    raw_categories = data.get("categories", {}) if isinstance(data, dict) else {}
    categories = {key: _as_float(raw_categories.get(key)) for key in CATEGORIES}

    flagged_categories = [key for key, score in categories.items() if score >= FLAG_THRESHOLD]
    max_score = max(categories.values()) if categories else 0.0

    return {
        "flagged": bool(flagged_categories),
        "categories": categories,
        "flagged_categories": flagged_categories,
        "severity": _severity(max_score),
        "explanation": str(data.get("explanation", "")) if isinstance(data, dict) else "",
    }
