# Dependencies, licenses and cost boundary

Checked against the dependency declarations and upstream package metadata on 26 December 2026. The GitHub Actions workflow runs pip-audit against the declared runtime and optional local requirements and uploads a complete installed Python-package license inventory as an artifact.

## Direct Python dependencies

| Package | Requirement | Published license | Used for |
|---|---|---|---|
| FastAPI | fastapi >=0.110 | MIT | HTTP API and routing |
| Uvicorn | uvicorn >=0.29 | BSD-3-Clause | ASGI server |
| HTTPX | httpx >=0.27 | BSD-3-Clause | Provider and model downloads |
| python-multipart | python-multipart >=0.0.9 | Apache-2.0 | File uploads |
| websockets | websockets >=13 | BSD-3-Clause | Provider live audio sessions |
| pypdf | pypdf >=4 | BSD-3-Clause | Reading PDF prompt/script inputs |
| Pillow | Pillow >=10 | HPND | Image processing |
| stable-diffusion-cpp-python | stable-diffusion-cpp-python ==0.4.7 (optional) | MIT | Optional local image engine binding |

The runtime requirements use lower bounds rather than a fully pinned lockfile. The exact transitive dependency versions therefore vary by installation date. Review the generated CI license inventory and pip-audit output for the resolved versions; do not treat this direct-dependency table as a complete transitive SBOM.

## External programs

| Program | License / caveat | Distribution in this repository |
|---|---|---|
| stable-diffusion.cpp | MIT upstream project | Built or downloaded separately by the local engine installer; executable is not committed |
| FFmpeg | LGPL-2.1-or-later by default; builds enabled with GPL components (for example libx264) are GPL | Not bundled; the user installs their own build. Check that build's configuration and license |
| eSpeak NG | GPL-3.0-or-later | Optional external executable; not bundled or linked by the application |

## Model weights

Model weights are separate from Python package licenses. Check the exact model revision before downloading or using it. The current local catalogue includes:

- Wan 2.2 TI2V-5B: Apache-2.0; the selected QuantStack GGUF states it is a direct conversion and retains the original model terms.
- Z-Image Turbo: Apache-2.0.
- SD 1.5 / SDXL variants: CreativeML OpenRAIL licenses with usage restrictions.
- DreamShaper 8: no license is stated in the model catalogue; avoid it until the rights holder's terms are verified.
- MiniMax H3: MiniMax H3 Community License, including territory and acceptable-use restrictions.
- LTX-2.3 / LTX-2.5: LTX Community License; the model package also includes Gemma components with separate terms.
- Wan2GP entries: each upstream model has its own terms.

The full model notes and upstream links are in [FREE_LOCAL_GUIDE.md](FREE_LOCAL_GUIDE.md).

## Cost boundary

- Local image and video generation uses the user's own computer and public model downloads; it does not call a paid inference API.
- Offline voiceover is optional and uses a separately installed eSpeak NG binary.
- Cloud provider models, music generation, voice cloning, voice conversion, AI clipping analysis and some studio operations remain provider-dependent and may incur charges. They are not required for local image/video generation.
- No paid cloud GPU, hosted deployment, subscription, API credit or payment card is required for the documented local path.
- Hardware, electricity, storage, internet and model download bandwidth remain the user's own costs.

