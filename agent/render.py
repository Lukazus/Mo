import json
import shutil
import subprocess
from pathlib import Path

from .config import ASSETS, H, W


def ffmpeg_binary() -> str:
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise SystemExit(
            "ffmpeg introuvable. Installe-le (apt/brew/winget) ou "
            "pip install imageio-ffmpeg"
        )


def _background_input(duration: float) -> list[str]:
    bg_vid = ASSETS / "bg.mp4"
    bg_img = ASSETS / "bg.jpg"
    if bg_vid.exists():
        return ["-stream_loop", "-1", "-i", str(bg_vid), "-t", f"{duration:.2f}"]
    if bg_img.exists():
        return ["-loop", "1", "-i", str(bg_img), "-t", f"{duration:.2f}"]
    return [
        "-f", "lavfi",
        "-i",
        f"gradients=s={W}x{H}:d={duration:.2f}:c0=1a1a2e:c1=16213e:c2=0f3460:speed=0.05",
    ]


def _probe_duration(ffmpeg: str, audio_path: Path) -> float:
    ffprobe = str(Path(ffmpeg).with_name("ffprobe"))
    try:
        out = subprocess.run(
            [ffprobe, "-v", "quiet", "-print_format", "json",
             "-show_format", str(audio_path)],
            check=True, capture_output=True, text=True,
        ).stdout
        return float(json.loads(out)["format"]["duration"])
    except Exception:
        return 30.0


def _fontsdir_arg() -> str:
    fonts_dir = ASSETS / "fonts"
    if fonts_dir.is_dir() and any(fonts_dir.glob("*.ttf")):
        return f":fontsdir='{str(fonts_dir).replace('\\', '/').replace(':', '\\:')}'"
    return ""


def render_video(item_id: str, item: dict) -> str:
    ffmpeg = ffmpeg_binary()
    audio = Path(item["audio"])
    srt = Path(item["srt"])
    out_path = audio.parent / "video.mp4"
    duration = _probe_duration(ffmpeg, audio)
    srt_escaped = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    vf = (
        f"scale={W}:{H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H},"
        f"subtitles='{srt_escaped}'{_fontsdir_arg()}:force_style="
        "'FontName=DejaVu Sans,FontSize=14,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,BorderStyle=1,Outline=2,"
        "Alignment=2,MarginV=180'"
    )
    cmd = [
        ffmpeg, "-y",
        *_background_input(duration),
        "-i", str(audio),
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", "fast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return str(out_path)
