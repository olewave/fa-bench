#!/usr/bin/env bash
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
# Build the nyra forced aligner's own environment and fetch its model.
#
# Package 0.3 brings its own eSpeak NG for words outside the lexicon, so no
# system package is needed. The `denoise` extra is the voice isolator that the
# nyra_fa_robust row switches on. It installs wheels only.
#
# The isolator is 3-4 times faster with the CUDA kernels that match the torch
# build. Add them with CUPY=cupy-cuda12x or CUPY=cupy-cuda13x, as
# `python -c "import torch; print(torch.version.cuda)"` says. The result is the
# same without them.
#
# The model is under the nyra health Non-Commercial Research License.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
LANGUAGE=${LANGUAGE:-en}
CUPY=${CUPY:-}

uv venv "$HERE/venv" --python 3.12
uv pip install --python "$HERE/venv/bin/python" "nyra-forced-aligner[denoise]==0.3.2" soundfile $CUPY

"$HERE/venv/bin/python" - <<PY
import torch
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
from nyra_align import Aligner
from nyra_align.model import resolve_isolator_weights
print("fetching the $LANGUAGE model and the shared encoder ...")
Aligner(language="$LANGUAGE", device="cpu")
print("fetching the voice isolator ...")
assert resolve_isolator_weights(), "the model repository has no isolator weights"
print("nyra_fa ok")
PY
