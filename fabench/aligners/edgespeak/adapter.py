# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""LattifAI's Lattice-3 aligner through EdgeSpeak, word tier only.

EdgeSpeak is LattifAI's closed runtime. Its Python client starts the runtime on
this machine and the audio is aligned locally. The runtime checks
``EDGESPEAK_API_KEY`` online and counts the audio against the account.
``params.device`` is ``cpu`` or ``cuda``. ``params.frame_shift_sec`` is the
model's frame step, 0.02 by default in the product.
"""

from __future__ import annotations

from fabench.aligners.subprocess_aligner import SubprocessAligner


class EdgeSpeak(SubprocessAligner):
    source = "orthographic"
    granularity = ("word",)
    default_model = "EdgeSpeak/Lattice-3"

    def _extra_argv(self) -> list[str]:
        """worker.py <jobs> <model> <device> <frame_shift_sec>."""
        return [str(self.params.get("device", "cpu")), str(self.params.get("frame_shift_sec", ""))]
