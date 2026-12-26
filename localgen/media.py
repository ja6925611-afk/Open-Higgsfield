"""Strict validation for locally generated MP4 files."""
from __future__ import annotations
import json
import shutil
import subprocess
from pathlib import Path
from providers import ProviderError

def validate_mp4(path: Path, *, require_audio: bool = False) -> dict:
    path = Path(path)
    if not path.is_file() or path.stat().st_size < 4096:
        raise ProviderError("The local video engine did not produce a non-empty MP4.")
    ffprobe, ffmpeg = shutil.which("ffprobe"), shutil.which("ffmpeg")
    if not ffprobe or not ffmpeg:
        raise ProviderError("ffprobe and ffmpeg are required to validate local MP4 output.")
    try:
        probe = subprocess.run(
            [ffprobe, "-v", "error", "-count_frames", "-show_entries",
             "format=format_name,duration:stream=codec_type,codec_name,nb_read_frames",
             "-of", "json", str(path)], check=True, capture_output=True, text=True, timeout=30)
        metadata = json.loads(probe.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ProviderError("The local video engine produced an unreadable MP4.") from exc
    streams = metadata.get("streams") or []
    videos = [item for item in streams if item.get("codec_type") == "video"]
    audios = [item for item in streams if item.get("codec_type") == "audio"]
    try:
        duration = float((metadata.get("format") or {}).get("duration") or 0)
        frames = int(videos[0].get("nb_read_frames") or 0) if videos else 0
    except (TypeError, ValueError, IndexError):
        duration, frames = 0.0, 0
    if not videos or duration <= 0 or frames < 2:
        raise ProviderError("The local MP4 has no valid video stream, duration, or decodable frames.")
    if require_audio and not audios:
        raise ProviderError("This video engine must produce an audio stream, but the MP4 has none.")
    try:
        subprocess.run([ffmpeg, "-v", "error", "-i", str(path), "-f", "null", "-"],
                       check=True, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ProviderError("FFmpeg could not decode the complete generated MP4.") from exc
    return metadata
