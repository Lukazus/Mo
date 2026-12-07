import json
import uuid
from pathlib import Path

from .config import OUT

QUEUE = OUT / "queue.json"


def _load() -> dict:
    if QUEUE.exists():
        return json.loads(QUEUE.read_text(encoding="utf-8"))
    return {}


def _save(data: dict) -> None:
    QUEUE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def add_idea(niche: str, idea: str) -> dict:
    data = _load()
    item_id = uuid.uuid4().hex[:8]
    data[item_id] = {
        "id": item_id,
        "niche": niche,
        "idea": idea,
        "status": "idea",
        "script": None,
        "audio": None,
        "srt": None,
        "video": None,
    }
    _save(data)
    return data[item_id]


def get(item_id: str) -> dict | None:
    return _load().get(item_id)


def all_items() -> list[dict]:
    return sorted(_load().values(), key=lambda x: x["id"])


def update(item_id: str, **fields) -> dict:
    data = _load()
    data[item_id].update(fields)
    _save(data)
    return data[item_id]


def draft_dir(item_id: str) -> Path:
    d = OUT / item_id
    d.mkdir(parents=True, exist_ok=True)
    return d
