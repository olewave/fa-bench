#!/usr/bin/env python
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Fairforth Align batch worker. Runs in evals/aligners/fairforth_align/venv.

argv: jobs.jsonl  model  revision

The package returns one span per whitespace-separated word of the transcript,
in order, so the times go back under the reference labels.
"""
import json
import sys

from fairforth_align import Aligner
from huggingface_hub import snapshot_download


def main() -> int:
    with open(sys.argv[1]) as f:
        jobs = [json.loads(l) for l in f if l.strip()]
    folder = snapshot_download(sys.argv[2], revision=sys.argv[3] if len(sys.argv) > 3 else None,
                               allow_patterns=["config.json", "vocab.json", "onnx/model_int8.onnx"])
    aligner = Aligner(folder)
    out = sys.stdout
    for j in jobs:
        try:
            words = aligner(j["audio_path"], j["transcript"], unit="word")
            spans = [[w.text, float(w.start), float(w.end)] for w in words]
            out.write(json.dumps({"item_id": j["item_id"], "words": spans, "phones": []}) + "\n")
        except Exception as e:  # one bad utterance must not end the batch
            out.write(json.dumps({"item_id": j["item_id"], "error": f"{type(e).__name__}: {e}"[:300]}) + "\n")
        out.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
