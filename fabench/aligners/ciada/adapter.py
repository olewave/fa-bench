# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Ciada, word tier only, in the venv that ``download_and_install.sh`` builds.

The package carries its models, so there is no checkpoint to fetch and the
worker runs offline. ``params.threads`` is the number of CPU threads,
``params.file_edge`` and ``params.pause`` are the two edge settings that
``evals/aligners/ciada/config.yaml`` describes.
"""

from __future__ import annotations

from fabench.aligners.subprocess_aligner import SubprocessAligner


class Ciada(SubprocessAligner):
    source = "orthographic"
    granularity = ("word",)
    default_model = "ciada"

    def _extra_argv(self) -> list[str]:
        """worker.py <jobs> <model> <threads> <file_edge> <pause>."""
        return [
            str(self.params.get("threads", 2)),
            str(self.params.get("file_edge", 0)),
            str(self.params.get("pause", 0)),
        ]
