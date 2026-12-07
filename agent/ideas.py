import json
import random
import re

from . import llm
from .store import add_idea

OFFLINE_ANGLES = [
    "3 erreurs que tout le monde fait",
    "l'astuce que personne ne connaît",
    "ce que j'aurais aimé savoir plus tôt",
    "la vérité que personne ne dit",
    "une méthode simple en 30 secondes",
    "le conseil à 2 € qui change tout",
    "pourquoi tu rates toujours à cause de ça",
    "la question que tout le monde ose pas poser",
]


def _offline_ideas(niche: str, count: int) -> list[str]:
    angles = random.sample(OFFLINE_ANGLES, k=min(count, len(OFFLINE_ANGLES)))
    return [f"{a} — {niche}" for a in angles]


def generate_ideas(niche: str, count: int) -> list[dict]:
    if llm.has_llm():
        system = (
            "Tu es un créateur de contenu TikTok expert en viralité francophone. "
            "Réponds uniquement en JSON."
        )
        user = (
            f"Génère {count} idées de vidéos TikTok dans la niche '{niche}'. "
            "Format JSON: {\"ideas\": [{\"hook\": \"...\", \"angle\": \"...\"}]} "
            "Chaque hook doit faire moins de 80 caractères et donner envie de rester."
        )
        raw = llm.chat(system, user, json_mode=True)
        ideas = json.loads(raw)["ideas"]
        items = []
        for i in ideas:
            title = f"{i.get('hook', '').strip()} — {i.get('angle', '').strip()}"
            items.append(add_idea(niche, title))
        return items
    items = []
    for idea in _offline_ideas(niche, count):
        items.append(add_idea(niche, idea))
    return items
