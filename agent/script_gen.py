import json
import re

from . import llm
from .store import get, update

MAX_SEGMENTS = 6
MAX_CHARS_PER_SEGMENT = 180

OFFLINE_TEMPLATE = {
    "hook": "Tu fais sûrement cette erreur sans le savoir.",
    "segments": [
        "La plupart des gens pensent que {idea} c'est compliqué, mais en vrai non.",
        "Voici les trois choses qui font vraiment la différence.",
        "Un : commence petit, mais commence aujourd'hui.",
        "Deux : mesure tes résultats chaque semaine.",
        "Trois : répète ce qui marche, supprime ce qui ne marche pas.",
        "Abonne-toi si tu veux la suite, il y a une astuce que je garde pour la partie deux.",
    ],
    "caption": "L'astuce est dans la vidéo 👆",
    "hashtags": ["#astuce", "#conseil", "#pourtoi"],
}


def _clean_script(raw: str) -> dict:
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    data = json.loads(raw)
    data["segments"] = [s.strip() for s in data["segments"] if s.strip()][
        :MAX_SEGMENTS
    ]
    data["hashtags"] = [
        h if h.startswith("#") else f"#{h}" for h in data.get("hashtags", [])
    ][:8]
    return data


def generate_script(item_id: str) -> dict:
    item = get(item_id)
    if not item:
        raise SystemExit(f"Idée inconnue : {item_id}")
    if llm.has_llm():
        system = (
            "Tu es un scénariste TikTok francophone. Style oral, phrases courtes, "
            "ton direct. Le script total doit durer 30 à 45 secondes à l'oral "
            f"(max {MAX_SEGMENTS} segments de moins de {MAX_CHARS_PER_SEGMENT} caractères). "
            "Réponds uniquement en JSON."
        )
        user = (
            f"Idée de vidéo (niche: {item['niche']}): {item['idea']}\n"
            "Format JSON: {\"hook\": \"...\", \"segments\": [\"...\"], "
            "\"caption\": \"...\", \"hashtags\": [\"...\"]}. "
            "Le premier segment EST le hook. Le dernier segment invite à s'abonner."
        )
        script = _clean_script(llm.chat(system, user, json_mode=True))
    else:
        script = json.loads(json.dumps(OFFLINE_TEMPLATE))
        script["segments"] = [
            s.format(idea=item["idea"]) for s in script["segments"]
        ]
    update(
        item_id,
        script=script,
        status="script",
    )
    return script
