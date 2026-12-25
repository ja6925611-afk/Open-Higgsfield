# Free local generation guide

Open Higgsfield's interface and Python package are MIT-licensed. The application can generate some images and videos locally without an API key or a per-generation service charge. Local inference is optional: it uses the computer's own CPU/GPU, memory, disk, electricity and network connection.

## What is genuinely local

| Capability | Local path in this branch | API key | Practical note |
|---|---|---:|---|
| Text-to-image | Z-Image Turbo; SD 1.5 / SDXL entries | No | Install the local image engine and model weights first. Local reference-image editing is not implemented by these entries. |
| Text-to-video | Wan 2.2 TI2V-5B and A14B; MiniMax H3; LTX entries | No | Requires a compatible local video engine, weights, FFmpeg and substantial GPU/RAM. Several entries are explicitly untested on real hardware. |
| Image-to-video | Wan 2.2 TI2V-5B and selected Wan2GP entries | No | Start-frame support depends on the selected model; local reference-video/audio workflows are not implemented. |
| Offline text-to-speech | Optional eSpeak NG executable, Arabic and English voices | No | Robotic/formant voice quality; Arabic pronunciation works best with fully diacritized text. |\n| Voice cloning, music generation, voice conversion | No local engine in this branch | — | These endpoints currently call a cloud provider. Do not assume they are free or offline. |
| AI Agent, studio automation, AI clipping analysis, AI editing/upscaling | Not available as fully local workflows | Usually yes | Some file operations and FFmpeg assembly are local, but model inference/chat/transcription depends on the selected provider. |

## Install optional offline speech (eSpeak NG)

The Voice Studio lists offline Arabic and English voices automatically when it finds the eSpeak NG command-line executable on PATH. Install it separately:

- Debian/Ubuntu: sudo apt install espeak-ng
- macOS with Homebrew: brew install espeak-ng
- Windows: use the official eSpeak NG Windows release/installer and ensure the executable is on PATH.

Restart Open Higgsfield after installation. The local TTS output is WAV. eSpeak NG is a compact formant synthesizer, so its voice sounds noticeably more synthetic than neural speech. Its Arabic voice currently works best with fully vowel-marked (diacritized) Arabic text; it is not a natural dialectal narrator. Only the TTS path is offline: music, cloning and voice conversion still require a cloud provider.

## Set up local image generation

1. Install Python 3.9+, a C++ compiler, CMake and the supported GPU backend.
2. Install application dependencies with: python -m pip install -r requirements.txt
3. For the Python image backend, install requirements-local.txt with the correct CUDA or Metal build flags. Alternatively, install the supported sd-cli engine.
4. Run python app.py, open http://127.0.0.1:8787, choose a model whose host is **This computer**, and download its weights once.
5. Generate. The local model path does not require an API key.

## Set up local video generation

The built-in stable-diffusion.cpp path requires Linux with the CUDA toolkit and compiler for the supplied build script, plus FFmpeg. Build it with:

~~~sh
sh scripts/build_video_engine.sh
~~~

Then choose a local video model and download its weights. Wan 2.2 TI2V-5B is the most practical built-in Wan entry in this list, but the listed Q8 weights and memory requirements are substantial (about 12.9 GB of model files; plan for roughly 12 GB or more of VRAM and 16 GB or more of system RAM, with additional headroom preferred). A14B variants need substantially more storage and memory.

Alternatively, install Wan2GP separately and configure its local folder in the app. The Wan2GP path is a bridge to that independently installed engine; it is not bundled or installed automatically by this repository.

## Persistence and restart behavior

The library stores local video request data while a job is running. If the app process stops unexpectedly, it re-queues the same request on the next local startup, provided the model and its referenced input files are still available. This restarts inference from the beginning; it does **not** restore GPU memory or resume an internal model checkpoint. A request is cleared from the recovery payload after success or failure.

## Licensing and costs

- The application repository is MIT-licensed; this does not relicense downloaded model weights.
- Z-Image Turbo and the listed Wan 2.2 model family are identified as Apache-2.0 in the model catalogue. Verify the exact upstream model card and license file for the revision you download.
- Stable Diffusion model families may use CreativeML OpenRAIL licenses; these include use restrictions and are not equivalent to Apache-2.0.
- DreamShaper's model page is reported by the code comments as having no clear license; avoid it until its terms are confirmed.
- MiniMax H3 and LTX use community licenses with additional restrictions; they are not OSI-approved open-source licenses. Do not use them commercially without checking the current license.
- Wan2GP's models each have their own terms; verify the selected model's license independently.
- eSpeak NG is a separate GPL-3.0-or-later dependency; it is launched as an external executable and is not bundled or linked into the MIT application. Check the current eSpeak NG license and any downstream distribution obligations.\n- No hosted GPU, paid API, cloud credit, subscription or paid deployment is required for the local paths. Your own hardware, power, storage and internet access are still required. This repository does not provide a free hosted GPU.

## Current limitations (do not mistake these for completed features)

- Offline TTS is available only when eSpeak NG is installed separately; it is a compact formant synthesizer, not a natural neural voice. Its Arabic support is limited and fully diacritized Arabic gives better results. Voice cloning, music generation and voice conversion remain cloud-only.
- Local video generation is not GPU-tested by this repository's CI. The CI runner has no supported GPU inference environment, and downloading multi-gigabyte model weights in CI would be inappropriate.
- Restart recovery re-queues a request from the start; it is not checkpoint-level continuation.
- Several local model entries and the Windows/AMD/macOS video combinations are not verified on real hardware.
