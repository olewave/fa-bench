#!/usr/bin/env bash
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

# Ciada for FA-Bench -- PRIVATE venv.
#
#   https://github.com/moglearn/ciada
#
# One pinned release from PyPI. The models are inside the wheel, so nothing else
# is fetched and the worker runs offline.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CIADA=${CIADA:-ciada==0.1.0}

uv venv --clear "$HERE/venv" --python 3.12
uv pip install --python "$HERE/venv/bin/python" \
    numpy==2.5.5 onnxruntime==1.32.0 soundfile==0.14.0 "$CIADA"
uv pip freeze --python "$HERE/venv/bin/python" > "$HERE/requirements.lock"

"$HERE/venv/bin/python" - <<'PY'
import ciada, numpy as np
r = ciada.align((np.random.default_rng(0).normal(0, 0.01, 16000).astype("float32"), 16000), ["okay"], "en")
print("ciada", ciada.__version__, "ok,", len(r.words), "word")
PY
