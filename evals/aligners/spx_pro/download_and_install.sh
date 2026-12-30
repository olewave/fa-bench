#!/usr/bin/env bash
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
revision=bb4dfd700b6d6520f26ac65ab5d22ab8c1336249
manifest=f42f664cc44961f0cac3af3cfa3b5aa988731a9f56b48937e1e35a696930114a
if [[ ! -x venv/bin/python ]]; then
    uv venv --python 3.12 venv
fi
uv pip install --python venv/bin/python 'huggingface-hub==0.36.2'
if [[ ! -f repo/SHA256SUMS || ! -f repo/weights.safetensors ]]; then
    venv/bin/python - "$revision" <<'PY'
import sys
from huggingface_hub import snapshot_download

snapshot_download("SurdAI/spx-aligner", revision=sys.argv[1], local_dir="repo")
PY
fi
(
    cd repo
    printf "%s  SHA256SUMS\n" "$manifest" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
uv pip install --python venv/bin/python ./repo
venv/bin/python - <<'PY'
from pathlib import Path
import spxalign

spxalign.check_model(Path("repo"))
print("SPX Aligner", spxalign.__version__, "ready")
PY
