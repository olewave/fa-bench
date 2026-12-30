# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""SPX Aligner English word alignment in Pro mode in the recipe's private interpreter."""
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

BATCH = 8


def predict(model, group):
    """Isolate failed clips without dropping the other items in a batch."""
    try:
        with redirect_stdout(sys.stderr):
            outputs = model.align_batch(
                [j["audio_path"] for j in group],
                [j["transcript"] for j in group],
                ["en"] * len(group),
                batch_size=BATCH,
            )
        return [
            {"item_id": j["item_id"],
             "words": [[w["word"], w["start"], w["end"]] for w in result["words"]]}
            for j, result in zip(group, outputs, strict=True)
        ]
    except Exception as exc:
        if len(group) == 1:
            return [{"item_id": group[0]["item_id"], "error": f"{type(exc).__name__}: {exc}"}]
        return [predict(model, [job])[0] for job in group]


def run(model, stream, info):
    jobs = []
    for line in stream:
        job = json.loads(line)
        try:
            duration = info(job["audio_path"]).duration
        except Exception as exc:
            yield {"item_id": job["item_id"], "error": f"{type(exc).__name__}: {exc}"}
            continue
        jobs.append((duration, job))
    jobs.sort(key=lambda pair: (pair[0], pair[1]["item_id"]))
    for i in range(0, len(jobs), BATCH):
        yield from predict(model, [job for _, job in jobs[i:i + BATCH]])


def main(jobs, model, device):
    with redirect_stdout(sys.stderr):
        import soundfile
        from spxalign import ForcedAligner

        aligner = ForcedAligner(Path(model), device=device, quality="pro", verify=True)
    with open(jobs, encoding="utf-8") as stream:
        for record in run(aligner, stream, soundfile.info):
            print(json.dumps(record, allow_nan=False), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
