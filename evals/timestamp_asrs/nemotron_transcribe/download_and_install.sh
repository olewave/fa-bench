#!/usr/bin/env bash
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

# NVIDIA Nemotron 3.5 Transcribe 30B-A4B, ASR WITH WORD TIMESTAMPS.
#   https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B
#
# Runs in transformers, which ships the model from 5.27.0. Own venv and own
# interpreter at run time. torch cu128 for the 12.9 driver, as everywhere here,
# and pinned back after the other installs (see parakeet_tdt for why).
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
MODEL=${MODEL:-nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B}
REVISION=${REVISION:-c889ab03f31f12d73b74227bc56f3d3b22ac1fa6}
uv venv "$HERE/venv" --python 3.12
uv pip install --python "$HERE/venv/bin/python" "transformers==5.27.1" accelerate scipy soundfile
uv pip install --python "$HERE/venv/bin/python" \
    --reinstall-package torch --reinstall-package torchaudio \
    "torch==2.11.0+cu128" "torchaudio==2.11.0+cu128" \
    --index-url https://download.pytorch.org/whl/cu128
env -u LD_LIBRARY_PATH "$HERE/venv/bin/python" - <<PY
import torch, transformers; print("torch", torch.__version__, "transformers", transformers.__version__)
assert torch.version.cuda, "torch is a CPU build, check the +cu128 tag above"
from huggingface_hub import snapshot_download
print(snapshot_download("$MODEL", revision="$REVISION"))
PY
"$HERE/venv/bin/python" -m pip freeze 2>/dev/null > "$HERE/requirements.observed" || uv pip freeze --python "$HERE/venv/bin/python" > "$HERE/requirements.observed"
