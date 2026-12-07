import asyncio
import re
from pathlib import Path

import edge_tts

from .config import TTS_VOICE
from .store import draft_dir, get, update


async def _synthesize(text: str, voice: str, audio_path: Path, srt_path: Path) -> None:
    communicate = edge_tts.Communicate(text, voice, boundary="WordBoundary")
    submaker = edge_tts.SubMaker()
    with open(audio_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)
    srt_path.write_text(_group_srt(submaker.get_srt()), encoding="utf-8")


def _group_srt(srt_text: str, max_words: int = 6, max_gap: float = 1.0) -> str:
    blocks = re.split(r"\n\s*\n", srt_text.strip())
    cues = []
    for block in blocks:
        lines = block.strip().splitlines()
        if len(lines) < 2:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+) --> (\d+):(\d+):(\d+)[,.](\d+)", lines[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        text = " ".join(lines[2:]).strip()
        if text:
            cues.append((start, end, text))
    grouped = []
    cur_words, cur_start, cur_end = [], None, None
    for start, end, text in cues:
        if cur_words and (len(cur_words) >= max_words or start - cur_end > max_gap):
            grouped.append((cur_start, cur_end, " ".join(cur_words)))
            cur_words = []
        if not cur_words:
            cur_start = start
        cur_words.append(text)
        cur_end = end
    if cur_words:
        grouped.append((cur_start, cur_end, " ".join(cur_words)))

    def fmt(t: float) -> str:
        h, rem = divmod(t, 3600)
        mnt, sec = divmod(rem, 60)
        return f"{int(h):02d}:{int(mnt):02d}:{int(sec):02d},{int((sec % 1) * 1000):03d}"

    out = []
    for i, (start, end, text) in enumerate(grouped, 1):
        out.append(f"{i}\n{fmt(start)} --> {fmt(end)}\n{text}\n")
    return "\n".join(out)


def generate_voiceover(item_id: str) -> dict:
    item = get(item_id)
    if not item or not item.get("script"):
        raise SystemExit(f"Pas de script pour : {item_id}. Lance d'abord 'script'.")
    script = item["script"]
    text = " ".join([script["hook"]] + script["segments"])
    d = draft_dir(item_id)
    audio_path = d / "voice.mp3"
    srt_path = d / "subs.srt"
    asyncio.run(_synthesize(text, TTS_VOICE, audio_path, srt_path))
    update(item_id, audio=str(audio_path), srt=str(srt_path), status="audio")
    return {"audio": audio_path, "srt": srt_path}
