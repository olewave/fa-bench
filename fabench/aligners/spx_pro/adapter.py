# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""SPX Aligner in Pro mode, using the released English word interface."""
from fabench.aligners.subprocess_aligner import SubprocessAligner


class SPXPro(SubprocessAligner):
    source = "orthographic"
    granularity = ("word",)
    default_model = "repo"

    def _extra_argv(self) -> list[str]:
        return [str(self.params.get("device", "auto"))]
