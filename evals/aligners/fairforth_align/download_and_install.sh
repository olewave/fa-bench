#!/usr/bin/env bash
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

# Fairforth Align for FA-Bench -- PRIVATE venv. CPU only.
#
#   https://github.com/maximilian-kornstein/fairforth-align
#   https://huggingface.co/Fairforth/align-20m-v2
#
# The package is installed at a pinned version and the model fetched at a pinned
# revision (the same pin as config.yaml), into the Hugging Face cache the worker
# reads, so the worker runs offline afterwards.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
VERSION=${VERSION:-0.2.0}
MODEL=${MODEL:-Fairforth/align-20m-v2}
REVISION=${REVISION:-aeb0ac66ade0cf63d1bb69626f659c6406afd1f5}

uv venv --clear "$HERE/venv" --python 3.12
uv pip install --python "$HERE/venv/bin/python" "fairforth-align==$VERSION"
uv pip freeze --python "$HERE/venv/bin/python" > "$HERE/requirements.lock"

"$HERE/venv/bin/python" - "$MODEL" "$REVISION" <<'PY'
import sys
from huggingface_hub import snapshot_download
from fairforth_align import Aligner, __version__
folder = snapshot_download(sys.argv[1], revision=sys.argv[2],
                           allow_patterns=["config.json", "vocab.json", "onnx/model_int8.onnx"])
Aligner(folder)
print("fairforth_align", __version__, "ok from", folder)
PY
