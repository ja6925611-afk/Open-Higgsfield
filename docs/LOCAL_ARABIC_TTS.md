# Offline Arabic speech synthesis

Open Higgsfield can synthesize Arabic speech locally with **eSpeak NG**. The local voice is discovered from the installed engine at runtime; the app only advertises `Arabic · Offline (eSpeak NG)` when the executable reports the `ar` voice. Requests use `model=local/espeak-ng` and do not require a provider key, paid API, credits, or network access after installation.

## Install

Ubuntu / Debian:

```bash
sudo apt-get update
sudo apt-get install -y espeak-ng ffmpeg
espeak-ng --voices | awk 'NR == 1 || $2 == "ar"'
```

The local Docker image installs both eSpeak NG and FFmpeg automatically. For other distributions, install the `espeak-ng` package with that distribution's package manager.

## Verify real Arabic output

```bash
python scripts/test_espeak_ng_arabic.py --output artifacts/arabic-espeak-ng.wav
ffprobe -v error -show_format -show_streams artifacts/arabic-espeak-ng.wav
```

The smoke test requires the Arabic voice, synthesizes a real WAV, checks PCM frames and non-silent sample energy, and validates the resulting file with ffprobe. It fails rather than reporting success if the engine, voice, ffprobe, or audio output is missing. Arabic eSpeak NG is a compact formant voice; it is intelligible but sounds synthetic. Arabic diacritics can improve pronunciation.

## Use it in the app

1. Start the local app with `python app.py` (or run the local Docker image).
2. Open the Audio section, then Text to Speech.
3. Choose **Arabic · Offline (eSpeak NG)** in the voice picker.
4. Enter Arabic text and press Generate. The generated WAV appears in History with native audio controls.

This path is separate from paid voice cloning, hosted speech providers, music generation, and video lipsync services. Those other features may still require provider credentials or charges.

## Video-generation hardware gate (not started by this task)

This audio change does not download or run Wan. For Wan 2.2 TI2V-5B at native 720p using the official Wan inference script, the upstream README specifies a single NVIDIA GPU with **at least 24 GB VRAM** when using its CPU-offload / dtype-conversion options. It notes 80 GB VRAM for running without those offload options. The model supports 720p at 24 FPS. The exact ComfyUI offload profile is a separate execution path and must be qualified independently; do not treat its lower community-reported VRAM figures as a guarantee for the official script.

Official reference: https://github.com/Wan-Video/Wan2.2#run-text-image-to-video-generation
