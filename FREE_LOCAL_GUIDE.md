# Free local generation guide

Open Higgsfield's interface and Python package are MIT-licensed. The application can generate some images and videos locally without an API key or a per-generation service charge. Local inference is optional: it uses the computer's own CPU/GPU, memory, disk, electricity and network connection.

**Android constraint:** an Android phone can open the web interface when it can reach the app server, but the local image/video models run on the machine hosting Open Higgsfield. The phone itself is not a practical Wan 2.2 TI2V-5B host. This repository does not include a free hosted GPU, so Android-only users need a separate computer they control or an actually available free GPU service; no such service is guaranteed here.

## What is genuinely local

| Capability | Local path in this branch | API key | Practical note |
|---|---|---:|---|
| Text-to-image | Z-Image Turbo; SD 1.5 / SDXL entries | No | Install the local image engine and model weights first. Local reference-image editing is not implemented by these entries. |
| Text-to-video | Wan 2.2 TI2V-5B and A14B; MiniMax H3; LTX entries | No | Requires a compatible local video engine, weights, FFmpeg and substantial GPU/RAM. Several entries are explicitly untested on real hardware. |
| Image-to-video | Wan 2.2 TI2V-5B and selected Wan2GP entries | No | Start-frame support depends on the selected model; local reference-video/audio workflows are not implemented. |
| Offline text-to-speech | Optional eSpeak NG executable, Arabic and English voices | No | Robotic/formant voice quality; Arabic pronunciation works best with fully diacritized text. |\n| Voice cloning, music generation, voice conversion | No local engine in this branch | — | These endpoints currently call a cloud provider. Do not assume they are free or offline. |
| AI Agent, studio automation, AI clipping analysis, AI editing/upscaling | Not available as fully local workflows | Usually yes | Some file operations and FFmpeg assembly are local, but model inference/chat/transcription depends on the selected provider. |

## Install optional offline speech (eSpeak NG)

The Voice Studio lists only the offline voices that the installed eSpeak executable reports. Arabic is shown only when an Arabic (ar) voice is actually installed; a legacy eSpeak build without Arabic will expose English only. Install it separately:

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

The built-in stable-diffusion.cpp path requires a compatible compiler and FFmpeg. The supplied script builds with CUDA on Linux and Metal on macOS; Windows users should use the separately installed Wan2GP path unless they build and validate the engine themselves. Build it with:

~~~sh
sh scripts/build_video_engine.sh
~~~

Then choose a local video model and download its weights. Wan 2.2 TI2V-5B is the most practical built-in Wan entry in this list, but the listed Q8 weights and memory requirements are substantial (about 12.9 GB of model files; plan for roughly 12 GB or more of VRAM and 16 GB or more of system RAM, with additional headroom preferred). A14B variants need substantially more storage and memory.

Alternatively, install Wan2GP separately and configure its local folder in the app. The Wan2GP path is a bridge to that independently installed engine; it is not bundled or installed automatically by this repository.

**Important audio distinction:** Wan 2.2 TI2V-5B produces video frames, not a speech/music soundtrack. The app's FFmpeg conversion does not invent audio. Use the optional offline eSpeak NG voiceover for a separate WAV track, or select an audio-capable local model such as MiniMax H3 / LTX only after checking its much larger resource needs and license. H3/LTX model audio support does not make the separate voice-cloning, voice-conversion or music-generation endpoints local.

## Run a real local MP4 smoke test

After installing the local video engine and downloading the Wan 2.2 TI2V-5B weights in the app, start Open Higgsfield on the same computer and run:

```bash
python scripts/smoke_local_video.py --seconds 2 --output ./smoke.mp4
```

The script submits a keyless local job to the running app, polls its job ID, downloads the MP4 and validates the video stream with `ffprobe`. It does not download weights, use a hosted provider or spend API credits. It fails clearly if the server, engine, model files or FFmpeg tools are missing. The default test is a 2-second 480p clip; allow several minutes and enough disk space. Wan 2.2 TI2V-5B does not produce an audio track.

## Persistence and restart behavior

The library stores local video request data while a job is running. If the app process stops unexpectedly, it re-queues the same request on the next local startup, provided the model and its referenced input files are still available. This restarts inference from the beginning; it does **not** restore GPU memory or resume an internal model checkpoint. A request is cleared from the recovery payload after success or failure.

## Licensing and costs

- The application repository is MIT-licensed; this does not relicense downloaded model weights.
- **Wan 2.2 TI2V-5B:** the [official Wan-AI model card](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) states Apache-2.0. The app's [QuantStack GGUF conversion](https://huggingface.co/QuantStack/Wan2.2-TI2V-5B-GGUF) also states Apache-2.0 and says the original model terms remain in force.
- **Z-Image Turbo:** the [official Tongyi-MAI model card](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) states Apache-2.0.
- **Stable Diffusion models:** the listed SDXL and SD 1.5 family entries use CreativeML OpenRAIL licenses. These carry use restrictions and are not equivalent to Apache-2.0.
- **DreamShaper 8:** the catalogue records that its Hugging Face page does not state a license. Do not use or distribute its weights until the rights holder's terms are verified.
- **MiniMax H3:** the [official model card](https://huggingface.co/MiniMaxAI/MiniMax-H3) uses the MiniMax H3 Community License, not Apache-2.0. Its current agreement excludes the United States, EU, United Kingdom and South Korea from its applicable territory and has an Acceptable Use Policy. Check the current agreement before use; do not treat it as a permissive open-source license.
- **LTX-2.3 / LTX-2.5:** the weights use LTX Community Licenses; the inference code has a separate Apache-2.0 license. LTX states that commercial production by an entity with at least US$10 million annual revenue requires a paid agreement; the LTX-2.3/2.5 model package also includes Gemma components with separate terms. Review the exact model version and terms before commercial use.
- **Wan2GP:** each model it can launch has its own terms. Verify the selected model card and license independently.
- **eSpeak NG:** the [official project](https://github.com/espeak-ng/espeak-ng) is GPL-3.0-or-later. It is launched as an external executable and is not bundled or linked into the MIT application. Check the current license and downstream distribution obligations.
- No hosted GPU, paid API, cloud credit, subscription or paid deployment is required for the local paths. Your own hardware, power, storage and internet access are still required. This repository does not provide a free hosted GPU.

## Current limitations (do not mistake these for completed features)

- Offline TTS is available only when eSpeak NG is installed separately; it is a compact formant synthesizer, not a natural neural voice. Its Arabic support is limited and fully diacritized Arabic gives better results. Voice cloning, music generation and voice conversion remain cloud-only.
- Local video generation is not GPU-tested by this repository's CI. The CI runner has no supported GPU inference environment, and downloading multi-gigabyte model weights in CI would be inappropriate.
- Restart recovery re-queues a request from the start; it is not checkpoint-level continuation.
- Several local model entries and the Windows/AMD/macOS video combinations are not verified on real hardware.
