from openai import OpenAI

from app.config import settings


def get_client() -> OpenAI:
    return OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
