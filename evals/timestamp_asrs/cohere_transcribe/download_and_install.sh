#!/usr/bin/env bash
# Copyright 2026 Cohere
# SPDX-License-Identifier: Apache-2.0

# Cohere Transcribe 2.0, both tracks, in its own venv.
#
# One venv and one worker serve the four recipes:
#   cohere_transcribe          2B,   ASR with timestamps   (this directory)
#   cohere_transcribe_nano     0.5B, ASR with timestamps   (exps/nano/)
#   cohere_transcribe_fa       2B,   forced alignment      (evals/aligners/cohere_transcribe_fa/)
#   cohere_transcribe_nano_fa  0.5B, forced alignment      (evals/aligners/cohere_transcribe_fa/exps/nano/)
#
# TRANSFORMERS: the model's classes (CohereAsrV2) come with
#   transformers==5.27.0
# which TRANSFORMERS_SPEC overrides with anything `uv pip install` takes.
#
# TORCH BUILD: cu128, as the other recipes, for a 12.9 host driver. Named with
# its local version and from the cu128 index alone, as granite_speech_plus's
# installer does: uv ranks an --extra-index-url above --index-url, and PyPI's
# torch 2.11.0 is a CUDA 13 build. torchaudio is needed for its forced_align,
# which align_word_timestamps runs.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
EVALS=$(cd "$HERE/../.." && pwd)
TRANSFORMERS_SPEC=${TRANSFORMERS_SPEC:-"transformers==5.27.0"}
export PIP_CONFIG_FILE=/dev/null

# Re-runnable: reuse a venv that already has an interpreter.
[ -x "$HERE/venv/bin/python" ] || uv venv "$HERE/venv" --python 3.12
uv pip install --python "$HERE/venv/bin/python" "torch==2.11.0+cu128" "torchaudio==2.11.0+cu128" \
    --index-url https://download.pytorch.org/whl/cu128
# transformers comes after torch, from PyPI with torch already satisfied, so the
# +cu128 build stays.
uv pip install --python "$HERE/venv/bin/python" --index-url https://pypi.org/simple \
    "$TRANSFORMERS_SPEC" "accelerate==1.16.0" "soundfile==0.14.0"
uv pip freeze --python "$HERE/venv/bin/python" > "$HERE/requirements.lock"

# Fetch both checkpoints at the revisions the recipes pin, and check that the
# processor and the model load, so a missing token or a wrong build fails here.
"$HERE/venv/bin/python" - "$EVALS" <<'PY'
import sys
from pathlib import Path

import torch
import torchaudio
import transformers
import yaml
from torchaudio.functional import forced_align  # noqa: F401, align_word_timestamps needs it
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

print("torch", torch.__version__, "cuda", torch.cuda.is_available(), "| torchaudio", torchaudio.__version__,
      "| transformers", transformers.__version__)
assert torch.version.cuda and torch.cuda.is_available(), "CUDA unavailable: check the torch build against the driver"
evals = Path(sys.argv[1])
recipes = [evals / "timestamp_asrs/cohere_transcribe/config.yaml",
           evals / "timestamp_asrs/cohere_transcribe/exps/nano/config.yaml",
           evals / "aligners/cohere_transcribe_fa/config.yaml",
           evals / "aligners/cohere_transcribe_fa/exps/nano/config.yaml"]
pins = sorted({(p["model"], p["revision"]) for p in (yaml.safe_load(r.read_text())["params"] for r in recipes)})
for model, revision in pins:
    print("fetching", model, "at", revision)
    AutoProcessor.from_pretrained(model, revision=revision)
    AutoModelForSpeechSeq2Seq.from_pretrained(model, revision=revision)
print("cohere_transcribe ok")
PY
