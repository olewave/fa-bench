# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""evals/aligners/edgespeak/worker.py: an alignment answer becomes [[word, start, end], ...]."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("es_worker", ROOT / "evals/aligners/edgespeak/worker.py")
worker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(worker)


def test_words_come_out_in_order_and_untimed_ones_are_skipped():
    answer = {"segments": [{"words": [{"word": "a", "start": 0.52, "end": 0.78}, {"word": "b", "start": None, "end": None}]},
                           {"words": [{"word": "c", "start": 1.0, "end": 1.2}]}]}
    assert worker.words_of(answer) == [["a", 0.52, 0.78], ["c", 1.0, 1.2]]
    assert worker.words_of({}) == []
