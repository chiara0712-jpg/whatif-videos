#!/usr/bin/env bash
# One-time setup for the Silent Capitalz line-art kit (safe to re-run).
set -e
pip install --break-system-packages -q kokoro-onnx soundfile opencv-python-headless pillow numpy >/dev/null
mkdir -p ~/kokoro
cd ~/kokoro
[ -s kokoro.onnx ] || curl -sSL -o kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s voices.bin ]  || curl -sSL -o voices.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
python3 -c "import kokoro_onnx, cv2, soundfile; print('kit ready')"
which ffmpeg >/dev/null && echo "ffmpeg ok"
