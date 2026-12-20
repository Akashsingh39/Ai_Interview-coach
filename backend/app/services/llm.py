"""Provider-agnostic LLM wrapper plus JSON parser."""

import json
import re

from fastapi import HTTPException
from ..config import settings


def complete(system: str, user: str, max_tokens: int = 1800) -> str:
    provider = settings.llm_provider.lower()

    try:
        if provider == "gemini":
            if not settings.gemini_api_key:
                raise HTTPException(503, "GEMINI_API_KEY is not set in backend/.env")

            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.gemini_api_key)

            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=user,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    max_output_tokens=max_tokens,
                ),
            )
            return response.text or ""

        elif provider == "anthropic":
            if not settings.anthropic_api_key:
                raise HTTPException(503, "ANTHROPIC_API_KEY is not set in backend/.env")

            import anthropic
            client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

            msg = client.messages.create(
                model=settings.anthropic_model,
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
            return "".join(b.text for b in msg.content if b.type == "text")

        elif provider == "openai":
            if not settings.openai_api_key:
                raise HTTPException(503, "OPENAI_API_KEY is not set in backend/.env")

            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key)

            res = client.chat.completions.create(
                model=settings.openai_model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            return res.choices[0].message.content or ""

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(502, f"LLM request failed: {exc}") from exc

    raise HTTPException(500, f"Unknown LLM_PROVIDER '{settings.llm_provider}'")


def complete_json(system: str, user: str, max_tokens: int = 1800):
    system += "\nRespond with valid JSON only. No prose, no markdown fences."
    raw = complete(system, user, max_tokens)
    raw = re.sub(r"```(?:json)?", "", raw).strip()

    starts = [i for i in (raw.find("{"), raw.find("[")) if i != -1]
    ends = [i for i in (raw.rfind("}"), raw.rfind("]")) if i != -1]

    if not starts or not ends:
        raise HTTPException(502, "LLM did not return JSON")

    try:
        return json.loads(raw[min(starts): max(ends) + 1])
    except json.JSONDecodeError as exc:
        raise HTTPException(502, f"Could not parse LLM JSON: {exc}") from exc
