"""
Thin wrapper around Google's google-genai SDK.

Two helpers are exposed to the rest of the app:
  - generate_structured(...): forces the model to return JSON matching a
    Pydantic schema (used for extraction / editing / risk assessment).
  - generate_text(...): plain conversational text (used for general chit-chat
    that shouldn't touch the form).
"""
from __future__ import annotations

import json
from typing import Type, TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel

from .config import GEMINI_API_KEY, GEMINI_MODEL

T = TypeVar("T", bound=BaseModel)

_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Copy backend/.env.example to backend/.env "
                "and paste in your Gemini API key from https://aistudio.google.com/apikey"
            )
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def generate_structured(system_prompt: str, user_content: str, schema: Type[T]) -> T:
    client = get_client()
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=user_content,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.2,
        ),
    )
    data = json.loads(response.text)
    return schema.model_validate(data)


def generate_text(system_prompt: str, user_content: str) -> str:
    client = get_client()
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=user_content,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.4,
        ),
    )
    return (response.text or "").strip()
