#!/usr/bin/env python3
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""BFA (Bournemouth Forced Aligner) 2.x in its OWN interpreter.

Protocol (fabench/aligners/subprocess_aligner.py):

    in : {"item_id":…, "audio_path":…, "transcript":…}
    out: {"item_id":…, "words":[[t,s,e,conf],…], "phones":[[t,s,e,conf],…]}

    argv: worker.py <jobs> <model|-> <preset> <device> [<nonspeech>] [<bonus>]

Mode A only: BFA is text-driven and phonemizes the transcript itself (espeak-ng
for the ph66 models such as CUPE-3-en, a ByT5 G2P for the std/mbfa models), so
there is no phone_seq to supply. Phone labels are IPA -- the adapter declares
`source = "ipa"` so the scorer canonicalizes them through that table.

`model` is a BFA model name (CUPE-3-en, mbfa-latin, ...); "-" takes the one the
preset picks. 2.x defaults the en-us preset to the std set on mbfa-latin.

`nonspeech` decides what happens to the entries BFA (from 2.1.0) adds to cover
gaps the text does not (clip edges, pauses between words). They are marked
`inserted: true`, belong to no word and are labelled SIL or noise from the
audio (2.2.0 also labels breath, when its `vad_breath` is on; it is off by
default). "drop" (default) removes them, leaving every phone of the
transcript plus the SIL the transcript's punctuation asked for, as 2.0 gave.
"sil" keeps them, all labelled SIL. BFA's own evaluation scores neither kind.

`bonus` is the onset bonus weight, given to `BFA(boundary_bonus_weight=...)`;
0 turns the bonus off. "-" leaves BFA's own default for the model.

The model is loaded ONCE for the batch.
"""
from __future__ import annotations

import json
import sys
from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly


def load_resample(path: str, target_sr: int):
    """Mono float64 at target_sr -- same polyphase ratio as fabench.audio."""
    x, sr = sf.read(path, always_2d=False)
    x = np.asarray(x)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr == target_sr:
        return x, sr
    g = gcd(int(sr), int(target_sr))
    return resample_poly(x, target_sr // g, sr // g).astype(np.float64), target_sr


def main(argv: list[str]) -> int:
    jobs_path = argv[0]
    model = argv[1] if len(argv) > 1 and argv[1] not in ("-", "") else None
    preset = argv[2] if len(argv) > 2 and argv[2] != "-" else "en-us"
    device = argv[3] if len(argv) > 3 else "cuda"
    nonspeech = argv[4] if len(argv) > 4 else "drop"
    if nonspeech not in ("drop", "sil"):
        raise SystemExit(f"bfa worker: nonspeech must be drop or sil, got {nonspeech!r}")
    bonus = float(argv[5]) if len(argv) > 5 and argv[5] not in ("-", "") else None

    import torch
    from bournemouth_aligner import BFA

    # `device.startswith` and NOT `device == "cuda"`. The cell runners pin a
    # card by passing "cuda:0" with CUDA_VISIBLE_DEVICES set, and an exact
    # match against "cuda" sent every one of those runs to the CPU without a
    # word. Same alignments, an order of magnitude slower: the MMS Buckeye
    # cells took 90 minutes on 32 cores while three Blackwells sat at 0%.
    device = device if (device.startswith("cuda")
                        and torch.cuda.is_available()) else "cpu"
    # warn_level=0: BFA prints nothing, so stdout carries only the records.
    al = BFA(preset=preset, model_name=model, device=device, warn_level=0,
             boundary_bonus_weight=bonus)
    sr = al.sample_rate

    with open(jobs_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            job = json.loads(line)
            rec = {"item_id": job["item_id"]}
            try:
                x, got_sr = load_resample(job["audio_path"], sr)
                wav = torch.tensor(x, dtype=torch.float32).unsqueeze(0)  # [1, N]
                out = al.process_sentence(job.get("transcript", ""), wav)
                dur = len(x) / got_sr
                phones, words = [], []
                for seg in out.get("segments", []):
                    for p in seg.get("phoneme_ts", []):
                        lab = p.get("ipa_label", p.get("phoneme_label", ""))
                        if p.get("inserted"):
                            if nonspeech == "drop":
                                continue
                            lab = "SIL"
                        s = min(max(p["start_ms"] / 1000.0, 0.0), dur)
                        e = min(max(p["end_ms"] / 1000.0, s), dur)
                        phones.append([lab, s, e, p.get("confidence")])
                    for w in seg.get("words_ts", []):
                        s = min(max(w["start_ms"] / 1000.0, 0.0), dur)
                        e = min(max(w["end_ms"] / 1000.0, s), dur)
                        words.append([str(w["word"]), s, e, w.get("confidence")])
                rec["words"], rec["phones"] = words, phones
            except Exception as e:
                rec["error"] = f"{type(e).__name__}: {e}"
            print(json.dumps(rec), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
