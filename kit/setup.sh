#!/bin/bash
# One-time setup for a fresh session. Safe to re-run.
set -e
KIT=/home/claude/whatif-videos/kit
pip install --break-system-packages -q kokoro-onnx soundfile playwright >/dev/null 2>&1 || true
python3 -c "import playwright" && (python3 -m playwright install chromium >/dev/null 2>&1 || true)
mkdir -p /home/claude/tts && cd /home/claude/tts
HF=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main
[ -s model.onnx ] || curl -sfL -o model.onnx $HF/onnx/model.onnx
for v in af_heart af_bella af_nova am_puck am_michael am_adam am_fenrir; do [ -s $v.bin ] || curl -sfL -o $v.bin $HF/voices/$v.bin; done
python3 - <<'P'
import numpy as np, glob, os
d={os.path.basename(f)[:-4]: np.fromfile(f,dtype=np.float32).reshape(-1,1,256) for f in glob.glob('*.bin')}
np.savez('voices.npz',**d); print('voices:',sorted(d))
P
cd $KIT && [ -d node_modules/three ] || (npm init -y >/dev/null && npm install -s three@0.170.0 >/dev/null)
echo "setup ok"
