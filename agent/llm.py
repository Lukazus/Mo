import requests

from .config import MISTRAL_API_KEY, MISTRAL_MODEL

API_URL = "https://api.mistral.ai/v1/chat/completions"


def has_llm() -> bool:
    return bool(MISTRAL_API_KEY)


def chat(system: str, user: str, json_mode: bool = False) -> str:
    payload = {
        "model": MISTRAL_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0.8,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    resp = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {MISTRAL_API_KEY}"},
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]
