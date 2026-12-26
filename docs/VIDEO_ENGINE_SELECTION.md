# Video-engine selection and LTX-2.5 integration

**Status: candidate integrated, not yet approved as the production winner. No video weights were downloaded and no video generation was claimed.**

## Decision

LTX-2.5 is the first candidate in the local engine picker because its official 2.5 release introduces native multi-shot generation, character/scene/lighting/voice continuity across cuts, a stronger distilled checkpoint, a diffusion video decoder, and synchronized audio-video generation. The official pipeline offers both a fast distilled path and a slower production-quality DFR refinement path. These are concrete workflow advantages over the current Wan 2.2 TI2V-5B path, which generates silent video and generally needs a separate audio workflow.

This is **not** a claim that LTX-2.5 has already beaten Wan 2.2 in a blind visual-quality test. No matched hardware, prompt set, output videos, or independent benchmark runs were available in this environment. Faces, character identity, camera motion, and cinematic realism must be evaluated with a fixed prompt/seed/reference suite before LTX-2.5 becomes the default winner.

## Official sources, code, weights, and license

- Code/runtime: https://github.com/Lightricks/LTX-2 — Apache-2.0.
- LTX-2.5 weights: https://huggingface.co/Lightricks/LTX-2.5 — LTX-2.x Community License, not Apache-2.0.
- Official model card quick start: https://github.com/Lightricks/LTX-2#-quick-start
- Official hardware guide: https://docs.ltx.io/open-source-model/getting-started/system-requirements
- Official model guide: https://docs.ltx.io/models/ltx-2-5

The official Python Distilled pack (22B transformer, Gemma 4 12B LTX text encoder, video VAE, audio VAE, and spatial upscaler) is about **66 GiB** in the official Lightricks README. The current model card identifies the distilled transformer as an **8-step** schedule. The ComfyUI-only INT8/ConvRot checkpoint is not loadable by the official PyTorch `ltx-pipelines` CLI; it is not a drop-in smaller checkpoint for this adapter. The NVFP4 distilled checkpoint requires Blackwell / `ltx-kernels` when used through `ltx-pipelines`. For this project, BF16 plus official `fp8-cast`/CPU-offload is the supported local path; the weights are still large. The model page requires accepting its terms; a Hugging Face read token may be needed for gated access. This project does not store or request that token.

### License boundary

The inference code is Apache-2.0. The weights are licensed separately under LTX-2.x Community License. The model card states that entities below US$10 million annual revenue may use the weights for commercial and production purposes at no cost under this Community License; entities at or above US$10 million (aggregating affiliates and subsidiaries under common control) need a paid Commercial Use Agreement. This is not an unrestricted permissive license: Attachment A use restrictions still apply at every revenue level. The hosted API has separate pricing and terms; this integration calls the local official pipeline only.

## Comparison (evidence-based limits)

| Dimension | LTX-2.5 | Wan 2.2 | CogVideoX |
|---|---|---|---|
| Faces / detail | Official 2.5 notes sharper faces/textures from the diffusion decoder; no independent matched face benchmark found | Strong 720p T2V/I2V capability; no native synchronized audio in TI2V-5B | Older generation; 5B/1.5 variants support 768p-class output, but no comparable face test |
| Character continuity | Native multi-shot explicitly targets character/environment/lighting/voice consistency across cuts | Can condition on images/first frame; no equivalent native multi-shot guarantee in TI2V-5B | No official native multi-shot continuity guarantee found |
| Camera / natural motion | Complex camera/action prompting via Gemma 4 12B; motion quality still needs matched test | Strong motion-oriented video model; 24fps TI2V-5B | Earlier generation and 8/16fps variants depending on model |
| Cinematic pipeline | DFR, generated keyframes, spatial detailing, optional temporal refinement, EXR/HDR workflows | Strong high-resolution video generation; external editing/finishing needed | Primarily short T2V/I2V clips; less extensive production toolchain |
| Synchronized audio | Native audio-video in same model and output | TI2V-5B does not generate synchronized audio; separate S2V workflow exists | No native synchronized audio in the cited CogVideoX models |
| Speed / memory | Distilled path is the fast path; official minimum 32GB VRAM, 32GB RAM, 100GB free; A100 80GB/H100 recommended. 66GiB weights | TI2V-5B official single-GPU guidance: >=24GB VRAM with offload; 80GB for faster no-offload | CogVideoX1.5-5B Diffusers table reports from 10GB BF16 / 7GB INT8, but performance and quality are from older architecture; reported 5s generation ~1000s on A100 for one listed path |
| Commercial use | Conditional LTX-2.x Community License; >=$10M revenue commercial entities need paid agreement | Wan2.2 repository states Apache-2.0 model license | CogVideoX model license permits research; commercial use requires registering for basic commercial license and is subject to visit cap |

The CogVideoX memory and speed numbers vary significantly by model, pipeline, precision, and implementation; they are not directly comparable to LTX-2.5. No cross-model timing winner is declared.

## Open-Higgsfield integration

- LTX-2.5 remains a selectable local video model beside existing local models; the user can choose the model in the existing model picker.
- The adapter calls the official `ltx_pipelines.distilled` CLI, not the old generic stable-diffusion.cpp video command.
- It supports T2V and one-image conditioning, requests audio-video output, and validates MP4 video + audio streams using ffprobe before returning the file.
- Wan2GP and other existing local model routes remain separate.
- Weight downloads are deliberately disabled in the app's generic download endpoint for LTX-2.5. The dedicated download script runs the hardware gate first.
- Engine/runtime and model paths can be overridden with `LTX25_HOME`, `LTX25_PYTHON`, and `LTX25_MODELS_DIR`.

## Hardware gate result in the current execution environment

Measured now: 3 CPU cores, 5.8 GiB RAM, about 30 GiB free disk, no `nvidia-smi`, PyTorch 2.10.0+cpu, CUDA unavailable.

This host fails every LTX-2.5 minimum (32 GiB VRAM, 32 GiB RAM, 100 GiB free disk). The 66 GiB weights alone exceed current free storage. Therefore:
- no model weights were downloaded;
- no runtime install was attempted;
- no LTX-2.5 video was generated;
- no visual/audio superiority over Wan 2.2 is claimed.

## Important commercial-license gate (reviewed 2026-12-26)

The model weights are **not Apache-2.0**. The current LTX-2.x Community License (dated 2026-08-11, amended 2026-11-11) applies to LTX-2.5 weights and is a separate, use-restricted license. The code repository is Apache-2.0 only for the inference code.

Do not treat LTX-2.5 as an unrestricted free/commercial engine:
- Entities with annual revenue of at least US$10 million (aggregated with controlled affiliates/subsidiaries) need a paid Commercial Use Agreement for commercial use.
- Section 2.2 defines a narrow non-commercial exception; revenue-generating or end-user-facing use is not covered by that exception. That does **not** remove the separate no-cost commercial grant advertised for entities below US$10M, but those entities must still comply with all use-based restrictions.
- Attachment A item 20 separately prohibits using LTX-2.x in a product, service, or application that directly competes with Lightricks' commercial offerings or is designed to replace/substitute those offerings, without a separate commercial license. Because Open-Higgsfield is a video-generation studio, this is a material licensing risk at any revenue level. Get written clarification/license clearance from Lightricks before enabling LTX-2.5 in the public-facing product; the US$10M threshold does not waive item 20.
- Redistribution/hosting requires passing through the complete license and making its use restrictions enforceable; transparency/watermark/provenance safeguards must not be disabled.

Accordingly, LTX-2.5 remains a **technical candidate / local evaluation adapter**, not the approved free-commercial default. Do not advertise or monetize LTX-backed generation until written licensing clearance is obtained. No API, trial credits, or cloud inference is used by this integration.

### Repeatable first-video command (no cloud API)

After the preflight passes, the user has accepted the LTX-2.5 model terms, and the official local runtime + weights are installed, start Open-Higgsfield and run:

```bash
python scripts/smoke_local_video.py --model local/ltx-2.5 --seconds 2 --output artifacts/ltx25-first.mp4
```

For a same-prompt, same-seed comparison with Wan 2.2, run the same command with `--model local/wan2.2-ti2v-5b` and compare the resulting MP4s. The smoke script verifies a real local job, downloads the resulting file from the local app, counts decodable frames with ffprobe, decodes the complete MP4 with ffmpeg, and requires an audio stream for LTX-2.5. Wan TI2V-5B is expected to be silent. No API key is required.

## Next validation gate

On a machine meeting the official minimum, run:

1. `scripts/install_ltx25_runtime.sh`
2. Review and accept the model license on the official Hugging Face model page.
3. `scripts/download_ltx25_weights.sh`
4. Generate fixed 5-second 720p test clips using identical prompts/seeds for LTX-2.5 and Wan 2.2.
5. Verify MP4 with ffprobe, extract frames, listen to generated audio, and score faces, identity continuity across cuts, camera motion, temporal artifacts, and prompt adherence. Record GPU, VRAM, runtime, peak memory, seed, model revision, and output hashes.
6. Run a blind human comparison before changing the default model.

## Important caveat

The LTX-2.5 integration is prepared but not operational on the current host. A green unit test or model-picker entry is not proof of video generation.


## Production-output validation added on the development branch

The local generation boundary validates media before returning success:
- localgen/media.py requires an MP4 larger than 4 KiB, positive duration, a video stream with at least two decoded frames, and a complete FFmpeg decode.
- LTX-2.5 additionally requires its promised audio stream.
- Wan2GP video output must be MP4 and pass the same decode check; image outputs retain image MIME types.
- The stable-diffusion.cpp video path validates the transcoded MP4 after conversion, rather than trusting the engine exit code alone.

These checks are deterministic unit-tested with mocked ffprobe/FFmpeg responses. They are not a real model-generation benchmark. A real WAN 2.2 test still requires a compatible NVIDIA GPU, installed local engine, and model weights. No hosted API or trial credit is used.
