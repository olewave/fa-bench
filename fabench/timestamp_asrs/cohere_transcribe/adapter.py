# Copyright 2026 Cohere
# SPDX-License-Identifier: Apache-2.0

"""Cohere Transcribe 2.0, ASR with word timestamps from one model and one call.

The model decodes its own words, and the same `generate` call returns, from the
same encoder pass, the logits of the two timing heads in the checkpoint: a word
timestamp (CTC) head on 80 ms frames and a word boundary head on the 10 ms
spectrogram frames. The processor force-aligns the decoded words on the CTC
head and moves each start and end to where the boundary head scores it
highest. No second model is loaded, so this is one system as shipped, not a
cascade.

NOT a forced aligner here: it ignores the reference transcript. The same
checkpoint handed the reference is `cohere_transcribe_fa` in fabench.aligners,
from one worker and one venv (evals/timestamp_asrs/cohere_transcribe/).

frame_s 0.010: the boundary head scores the 10 ms spectrogram frames, and every
time it returns is a whole number of them.
"""
from __future__ import annotations

import json

from fabench.timestamp_asrs.subprocess_asr import SubprocessTimestampASR

#: The worker's settings and their defaults, the model card's own. The recipe's
#: params override them, so a config.yaml states every one the run uses.
SETTINGS = {
    "revision": None,
    "device": "cuda",
    "dtype": "bfloat16",
    "batch_size": 32,
    "language": "en",
    "transcript_mode": "verbatim",
    "timestamp_mode": "boundary_head",
}


def worker_argv(params: dict, task: str) -> list[str]:
    """`<task> <settings>` after the worker's `<jobs> <model>`."""
    settings = {k: params.get(k, default) for k, default in SETTINGS.items()}
    return [task, json.dumps(settings, sort_keys=True)]


class CohereTranscribe(SubprocessTimestampASR):
    default_model = "CohereLabs/cohere-transcribe-2.0"
    frame_s = 0.010

    def _extra_argv(self) -> list[str]:
        return worker_argv(self.params, "transcribe")
