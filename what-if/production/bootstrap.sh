#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
python -m venv .venv
.venv/bin/pip install -q numpy scipy soundfile kokoro-onnx==0.6.1 faster-whisper openpyxl socksio
npm_config_cache=/tmp/nq-npm npm install --prefix offside --no-audit --no-fund
mkdir -p what-if/.models
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  test -s "what-if/.models/$f" || curl -fL --retry 2 "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f" -o "what-if/.models/$f.tmp"
  test ! -f "what-if/.models/$f.tmp" || mv "what-if/.models/$f.tmp" "what-if/.models/$f"
done
