# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""BFA — Bournemouth Forced Aligner (Rehman et al. 2025, arXiv:2509.23147).

Neural aligner (2.x: CUPE-3 / mbfa acoustic models at 5 ms frames and a
segmental Viterbi decoder): given a transcript it phonemizes it (espeak-ng for
ph66 models, a ByT5 G2P for std ones) and places per-phone onset/offset
boundaries with confidence (and word timings). Phone labels are IPA ->
canonical via the `ipa` normalization source.

Mode A (from text) only: BFA drives itself from the transcript's G2P.

Runs in its OWN interpreter (fabench/aligners/subprocess_aligner.py). It used to
import torch in-process from the shared .venv, which meant its published numbers
were set by whatever that shared environment resolved to -- installing whisperx
there once moved torch under it, which is the exposure this removes.
"""
from __future__ import annotations

from fabench.aligners.subprocess_aligner import SubprocessAligner


class BFA(SubprocessAligner):
    name = "bfa"
    source = "ipa"
    emits_confidence = True
    granularity = ("word", "phone")
    default_model = "-"              # "-" = the model the preset picks

    def _extra_argv(self) -> list[str]:
        """worker.py <jobs> <model|-> <preset> <device> <nonspeech> <bonus>.

        ``bonus`` is the recipe's ``boundary_bonus_weight``, given to
        ``BFA(boundary_bonus_weight=...)``, or "-" when the recipe sets none
        and BFA uses its own default for the model.
        """
        bonus = self.params.get("boundary_bonus_weight")
        return [str(self.params.get("preset", "en-us")),
                str(self.params.get("device", "cuda")),
                str(self.params.get("nonspeech", "drop")),
                "-" if bonus is None else repr(float(bonus))]
