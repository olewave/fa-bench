#!/usr/bin/env python
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Batch forced-alignment worker for LattifAI's EdgeSpeak runtime.

Runs in evals/aligners/edgespeak/venv (download_and_install.sh). The client
starts the runtime once and every item goes through it.

    argv: <jobs.jsonl> <model> <device> <frame_shift_sec or "">
    in  : {"item_id": ..., "audio_path": ..., "transcript": ...}
    out : {"item_id": ..., "words": [[text, start, end], ...], "n_unplaced": N, "billed_s": S}
          {"item_id": ..., "error": "..."}

One word per ``transcript.split()`` token, in order (``word_boundaries="input"``).
An error line names the exception type only, since the runtime's message can
quote the transcript.
"""

import json
import sys


def words_of(answer: dict) -> list[list]:
    """[[word, start, end], ...] from an alignment answer, skipping words with no time."""
    return [[w["word"], float(w["start"]), float(w["end"])]
            for seg in answer.get("segments") or [] for w in seg.get("words") or []
            if w.get("start") is not None and w.get("end") is not None]


def main() -> int:
    jobs_path, model, device, frame_shift = sys.argv[1:5]
    out = sys.stdout
    sys.stdout = sys.stderr
    import edgespeak

    with open(jobs_path) as f:
        jobs = [json.loads(line) for line in f if line.strip()]
    options = {"language": "en", "word_boundaries": "input", "model": model}
    if frame_shift:
        options["frame_shift_sec"] = float(frame_shift)

    with edgespeak.EdgeSpeak(device=device, startup_timeout=600) as client:
        print(f"# edgespeak client {edgespeak.__version__} runtime {client.cli_version} "
              f"model={model} device={device} frame_shift={frame_shift or 'default'}", file=sys.stderr)
        for job in jobs:
            try:
                answer = client.align(job["audio_path"], text=job["transcript"], **options)
                words = words_of(answer)
                record = {
                    "item_id": job["item_id"],
                    "words": words,
                    "n_unplaced": len(job["transcript"].split()) - len(words),
                    "billed_s": (answer.get("usage") or {}).get("seconds"),
                }
            except Exception as e:
                record = {"item_id": job["item_id"],
                          "error": f"{type(e).__name__} {getattr(e, 'status_code', '')}".strip()}
            out.write(json.dumps(record) + "\n")
            out.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
