#!/usr/bin/env python3
"""Generate and verify real Arabic WAV speech using the installed eSpeak NG binary."""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

TEXT = "مَرْحَبًا بِكُمْ فِي اسْتُودْيُو أُوفِن هِيغْزْفِيلْد. هَذَا اخْتِبَارٌ لِتَوْلِيدِ الصَّوْتِ الْعَرَبِيِّ بِدُونِ اتِّصَالٍ بِالْإِنْتَرْنِتِ."


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="artifacts/arabic-espeak-ng.wav")
    args = parser.parse_args()
    binary = shutil.which("espeak-ng")
    if not binary:
        raise SystemExit("FAIL: espeak-ng is not installed")
    voices = subprocess.run([binary, "--voices"], check=True, capture_output=True, text=True, timeout=10)
    arabic = [line for line in voices.stdout.splitlines() if len(line.split()) > 1 and line.split()[1].lower() == "ar"]
    if not arabic:
        raise SystemExit("FAIL: eSpeak NG did not report an Arabic (ar) voice")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="oh-ar-tts-") as temp:
        script = Path(temp) / "arabic.txt"
        script.write_text(TEXT, encoding="utf-8")
        subprocess.run([binary, "-v", "ar", "-s", "145", "-f", str(script), "-w", str(output)],
                       check=True, capture_output=True, timeout=120)
    with wave.open(str(output), "rb") as wav:
        channels, width, rate, frames = wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()
        samples = wav.readframes(frames)
    if width != 2 or frames == 0:
        raise SystemExit("FAIL: WAV has an invalid PCM format or no frames")
    values = [int.from_bytes(samples[i:i+2], "little", signed=True) for i in range(0, len(samples), 2)]
    rms = math.sqrt(sum(value * value for value in values) / len(values)) if values else 0.0
    nonzero = sum(value != 0 for value in values)
    if rms < 25 or nonzero < rate // 20:
        raise SystemExit(f"FAIL: generated audio is silent/near-silent (RMS={rms:.2f}, nonzero={nonzero})")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration:stream=codec_name,sample_rate,channels",
                            "-of", "json", str(output)], check=True, capture_output=True, text=True, timeout=15)
    metadata = json.loads(probe.stdout)
    duration = float(metadata.get("format", {}).get("duration") or 0)
    if duration <= 0 or not metadata.get("streams"):
        raise SystemExit("FAIL: ffprobe could not validate the generated WAV")
    print(json.dumps({"status": "PASS", "engine": "eSpeak NG", "voice": "ar", "output": str(output),
                      "bytes": output.stat().st_size, "duration_seconds": round(duration, 3),
                      "sample_rate": rate, "channels": channels, "rms": round(rms, 2),
                      "nonzero_samples": nonzero, "ffprobe": metadata}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
