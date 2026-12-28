#!/bin/bash
# Installs the voice model and drawing tools. Safe to run again.
set -e
D=${REEL_MODELS:-$HOME/.reel-models}; mkdir -p "$D"
pip install -q --break-system-packages kokoro-onnx soundfile pocketsphinx cairocffi numpy 2>&1 | grep -iv warning || true
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s "$D/$f" ] || { curl -sSL --fail -o "$D/$f.part" "$B/$f"; mv "$D/$f.part" "$D/$f"; }; done
which ffmpeg >/dev/null && fc-list | grep -qi poppins && echo "ready: $D"
