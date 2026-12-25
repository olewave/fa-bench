# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Fairforth Align, word tier only, own venv.

https://huggingface.co/Fairforth/align-20m-v2  ·  https://github.com/maximilian-kornstein/fairforth-align

A 20M-parameter wav2vec 2.0 style CTC model over characters (8 layers of 384,
20 ms frames). The ``fairforth-align`` package runs its 27 MB int8 ONNX export
on CPU with numpy and ONNX Runtime, no PyTorch. It takes audio and the
reference transcript and returns one span per word.

``params.model`` is the Hugging Face repo and ``revision`` pins its commit.
"""

from __future__ import annotations

from fabench.aligners.subprocess_aligner import SubprocessAligner


class FairforthAlign(SubprocessAligner):
    source = "orthographic"
    granularity = ("word",)
    default_model = "Fairforth/align-20m-v2"

    def _extra_argv(self) -> list[str]:
        """worker.py <jobs> <model> <revision>."""
        return [str(self.params.get("revision", "main"))]
