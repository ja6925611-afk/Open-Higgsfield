#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# This gate is intentionally before hf download: do not fetch ~66 GiB on an unsupported host.
python -m localgen.ltx25 > /tmp/open-higgsfield-ltx25-preflight.json || {
  cat /tmp/open-higgsfield-ltx25-preflight.json
  echo "LTX-2.5 hardware gate failed. No model weights were downloaded." >&2
  exit 2
}
cat /tmp/open-higgsfield-ltx25-preflight.json

LTX_HOME="${LTX25_HOME:-$ROOT/engines/LTX-2}"
MODEL_DIR="${LTX25_MODELS_DIR:-$ROOT/models/ltx-2.5}"
PY="$LTX_HOME/.venv/bin/python"
[ -x "$PY" ] || { echo "Install the official LTX runtime first." >&2; exit 2; }
mkdir -p "$MODEL_DIR"
cd "$LTX_HOME"
uv run hf download Lightricks/LTX-2.5 \
  diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors \
  text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors \
  vae/ltx-2.5-video-vae-bf16.safetensors \
  vae/ltx-2.5-audio-vae-bf16.safetensors \
  latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors \
  --local-dir "$MODEL_DIR"
echo "Downloaded LTX-2.5 weights. Verify the model page terms were accepted on Hugging Face."
