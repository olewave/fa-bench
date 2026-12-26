#!/usr/bin/env python
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Batch forced-alignment worker for the ciada package.

Runs in evals/aligners/ciada/venv (download_and_install.sh).

    argv: <jobs.jsonl> <model> <threads> <file_edge> <pause>
    in  : {"item_id": ..., "audio_path": ..., "transcript": ...}
    out : {"item_id": ..., "words": [[text, start, end], ...], "n_unplaced": N}
          {"item_id": ..., "error": "..."}

One word per ``transcript.split()`` token, in order. The edges are then moved by
``Alignment.tightened(file_edge, pause)``; config.yaml says what the two do.
The models are part of the package, so ``model`` is only a label.
"""

import json
import sys


def main() -> int:
    jobs_path, _model, threads, file_edge, pause = sys.argv[1:6]
    out = sys.stdout
    sys.stdout = sys.stderr
    import ciada
    import ciada.network
    import ciada.speech

    ciada.speech.THREADS = ciada.network.THREADS = int(threads)
    print(f"# ciada {ciada.__version__} threads={threads}", file=sys.stderr)

    with open(jobs_path) as f:
        jobs = [json.loads(line) for line in f if line.strip()]

    for job in jobs:
        try:
            result = ciada.align(job["audio_path"], job["transcript"].split(), "en")
            words = result.tightened(float(file_edge), float(pause)).words
            record = {
                "item_id": job["item_id"],
                "words": [[w.text, float(w.start), float(w.end)]
                          for w in words if w.start is not None],
                "n_unplaced": sum(w.start is None for w in words),
            }
        except Exception as e:
            record = {"item_id": job["item_id"], "error": f"{type(e).__name__}: {e}"[:300]}
        out.write(json.dumps(record) + "\n")
        out.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
