#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# This gate runs before cloning the runtime or downloading any model file.
python -m localgen.ltx25 > /tmp/open-higgsfield-ltx25-preflight.json || {
  cat /tmp/open-higgsfield-ltx25-preflight.json
  echo "LTX-2.5 hardware gate failed. No runtime or model weights were downloaded." >&2
  exit 2
}
cat /tmp/open-higgsfield-ltx25-preflight.json

command -v git >/dev/null || { echo "git is required" >&2; exit 2; }
command -v uv >/dev/null || { echo "Install Astral uv first: https://docs.astral.sh/uv/getting-started/installation/" >&2; exit 2; }
DEST="${LTX25_HOME:-$ROOT/engines/LTX-2}"
if [ -e "$DEST" ] && [ ! -f "$DEST/pyproject.toml" ]; then
  echo "Refusing to overwrite non-LTX directory: $DEST" >&2
  exit 2
fi
if [ ! -d "$DEST/.git" ]; then
  mkdir -p "$(dirname "$DEST")"
  git clone --depth 1 https://github.com/Lightricks/LTX-2.git "$DEST"
fi
cd "$DEST"
uv sync --extra natten
echo "LTX-2.5 runtime installed. Model weights were NOT downloaded."
echo "Next, after reviewing the model license, run scripts/download_ltx25_weights.sh."
