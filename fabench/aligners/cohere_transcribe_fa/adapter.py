# Copyright 2026 Cohere
# SPDX-License-Identifier: Apache-2.0

"""Cohere Transcribe 2.0 in FORCED-ALIGNMENT mode, audio and reference transcript.

The checkpoint's own timing heads place the words it is given: the processor
force-aligns the reference on the word timestamp (CTC) head, 80 ms frames, and
the word boundary head then moves each start and end to the 10 ms spectrogram
frame it scores highest near the CTC position, keeping the words in order.
Nothing is decoded and no second model is loaded.

Distinct from `fabench.timestamp_asrs.cohere_transcribe`, which decodes its own
words. Same checkpoint, same worker, same venv, different input:

    cohere_transcribe      audio only           -> timestamp_asrs (track 2)
    cohere_transcribe_fa   audio + reference    -> aligners       (track 1)

Word level only: there is no phone tier.
"""
from __future__ import annotations

from fabench.aligners.subprocess_aligner import SubprocessAligner
from fabench.timestamp_asrs.cohere_transcribe.adapter import worker_argv


class CohereTranscribeFA(SubprocessAligner):
    source = "orthographic"
    emits_confidence = False
    granularity = ("word",)
    default_model = "CohereLabs/cohere-transcribe-2.0"
    #: the word boundary head scores the 10 ms spectrogram frames
    frame_s = 0.010

    def _extra_argv(self) -> list[str]:
        return worker_argv(self.params, "forced_align")
