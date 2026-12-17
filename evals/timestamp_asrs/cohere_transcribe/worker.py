#!/usr/bin/env python
# Copyright 2026 Cohere
# SPDX-License-Identifier: Apache-2.0

"""Cohere Transcribe 2.0 batch worker, BOTH tracks, in its own interpreter.

    argv: jobs.jsonl  model  task  settings

    task  transcribe    audio only -> its own words + times    (timestamp_asrs, track 2)
          forced_align  audio + reference text -> word times   (aligners, track 1)

    in : {"item_id":..., "audio_path":..., "transcript":...}   (no transcript for transcribe)
    out: {"item_id":..., "words": [[word, start_s, end_s], ...]}
         {"item_id":..., "error": "..."}

`settings` is a JSON object built from the recipe's params by the adapters
(fabench/timestamp_asrs/cohere_transcribe/adapter.py): revision, device,
dtype, batch_size, language, transcript_mode and timestamp_mode.

Both tasks are the model card's own calls, on one checkpoint:

  transcribe    processor.apply_transcription_request
                -> model.generate(..., return_alignment_logits=True)
                -> processor.decode -> processor.align_word_timestamps
  forced_align  processor.apply_transcription_request
                -> model.model.encoder(..., output_hidden_states=True)
                -> model.get_alignment_logits
                -> processor.align_word_timestamps on the reference text

Earlier builds of the model's code, from before the two heads' logits were
grouped as `alignment_logits`, name them apart:
generate(..., return_word_timestamp_logits=True), get_word_timestamp_logits,
and align_word_timestamps(..., word_boundary_logits=...). The worker calls
whichever the installed build has; the alignment is the same. Builds whose
align_word_timestamps takes no `timestamp_mode` refine the times with the word
boundary head whenever its logits are given, which is `boundary_head`.

`generate` returns the words and, from the same encoder pass, the logits of
the two timing heads in the checkpoint: the word timestamp (CTC) head on 80 ms
frames and the word boundary head on the 10 ms spectrogram frames.
`align_word_timestamps` force-aligns the words on the CTC head, then moves each
start and end to where the boundary head scores it highest, near the CTC
position. No second model is loaded. Decoding is greedy, the checkpoints'
default and the only decoding that returns the timing logits from the same
call.

The feature extractor's dither (1e-5) stays on, as shipped. It is seeded by
each recording's length, so the features do not depend on the batch. Items are
batched in order of duration, which keeps the padding small; a batch that
fails is retried one item at a time, so one bad file costs only itself.

An utterance whose words cannot be placed (a word outside the CTC head's
vocabulary, fewer frames than labels) comes back from the processor with no
words and an `alignment_error`; it is reported as an error, so the scorer
counts it absent. Forced alignment takes recordings up to the feature
extractor's 30 s chunk (every FA-Bench utterance is shorter), since a reference
text cannot be split across chunks; longer ones are reported as errors.
"""
from __future__ import annotations

import inspect
import json
import sys
import time

SAMPLE_RATE = 16000
TASKS = ("transcribe", "forced_align")


def load_audio(path: str):
    """Mono float32 at 16 kHz, as the processor takes it."""
    import numpy as np
    import soundfile as sf

    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    if sr != SAMPLE_RATE:
        import torch
        import torchaudio.functional as AF

        x = AF.resample(torch.from_numpy(np.ascontiguousarray(x)), sr, SAMPLE_RATE).numpy()
    return np.ascontiguousarray(x, dtype=np.float32)


def words_of(result: dict) -> list[list]:
    return [[c["text"], float(c["timestamp"][0]), float(c["timestamp"][1])] for c in result["chunks"]]


def record(item_id: str, result: dict, task: str) -> dict:
    words = words_of(result)
    error = result.get("alignment_error")
    if error and not words:
        return {"item_id": item_id, "error": f"alignment: {error}"[:300]}
    rec = {"item_id": item_id, "words": words}
    if task == "transcribe":
        rec["transcript"] = result["text"]
    if error:
        rec["alignment_error"] = error[:300]
    return rec


class Model:
    def __init__(self, name: str, settings: dict):
        import torch
        from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

        self.torch = torch
        device = str(settings.get("device") or "cuda")
        if device.startswith("cuda") and not torch.cuda.is_available():
            device = "cpu"
        # bf16 is how the model card runs it on a GPU; on a CPU it would only be slow.
        dtype = getattr(torch, settings.get("dtype") or "bfloat16") if device != "cpu" else torch.float32
        revision = settings.get("revision") or None
        self.processor = AutoProcessor.from_pretrained(name, revision=revision)
        self.model = AutoModelForSpeechSeq2Seq.from_pretrained(
            name, revision=revision, dtype=dtype, device_map=device).eval()
        self.language = settings.get("language") or "en"
        self.transcript_mode = settings.get("transcript_mode") or "verbatim"
        self.timestamp_mode = settings.get("timestamp_mode") or "boundary_head"
        fe = self.processor.feature_extractor
        self.max_forced_s = float(fe.max_audio_clip_s) - float(fe.overlap_chunk_second)
        # the two heads' logits grouped as `alignment_logits`, or (older builds) apart
        self.grouped = hasattr(self.model, "get_alignment_logits")
        import transformers

        if "timestamp_mode" in inspect.signature(self.processor.align_word_timestamps).parameters:
            self.mode = {"timestamp_mode": self.timestamp_mode}
        elif self.timestamp_mode == "boundary_head":
            self.mode = {}
        else:
            raise ValueError(f"timestamp_mode {self.timestamp_mode!r}: this build of the model's code takes none "
                             "and always refines the times with the word boundary head (boundary_head)")

        print(json.dumps({
            "model": name, "revision": getattr(self.model.config, "_commit_hash", None) or revision,
            "device": device, "gpu": torch.cuda.get_device_name() if device.startswith("cuda") else None,
            "dtype": str(dtype), "torch": torch.__version__, "transformers": transformers.__version__,
            "timing_api": "alignment_logits" if self.grouped else "word_timestamp_logits",
            "settings": settings,
        }), file=sys.stderr, flush=True)

    def inputs(self, audio: list):
        inputs = self.processor.apply_transcription_request(
            audio, language=self.language, transcript_mode=self.transcript_mode)
        return inputs.to(self.model.device, dtype=self.model.dtype)

    def align(self, texts: list[str], logits, inputs, **kwargs) -> list[dict]:
        """align_word_timestamps on the alignment logits, or on an output holding the two heads' logits apart."""
        if self.grouped:
            return self.processor.align_word_timestamps(
                texts, logits, inputs["attention_mask"], language=self.language, **self.mode, **kwargs)
        return self.processor.align_word_timestamps(
            texts, logits.word_timestamp_logits, inputs["attention_mask"], language=self.language,
            word_boundary_logits=logits.word_boundary_logits, **self.mode, **kwargs)

    def transcribe(self, audio: list) -> list[dict]:
        inputs = self.inputs(audio)
        timing = "return_alignment_logits" if self.grouped else "return_word_timestamp_logits"
        with self.torch.no_grad():
            out = self.model.generate(**inputs, **{timing: True}, do_sample=False, num_beams=1)
        texts = self.processor.decode(out.sequences, skip_special_tokens=True)
        return self.align(texts, out.alignment_logits if self.grouped else out, inputs,
                          audio_chunk_index=inputs["audio_chunk_index"])

    def forced_align(self, audio: list, texts: list[str]) -> list[dict]:
        inputs = self.inputs(audio)
        if len(inputs["audio_chunk_index"]) != len(audio):
            raise ValueError("a recording longer than one chunk reached forced alignment")
        features, mask = inputs["input_features"], inputs["attention_mask"]
        with self.torch.no_grad():
            if self.grouped:
                encoder_outputs = self.model.model.encoder(features, attention_mask=mask, output_hidden_states=True)
                logits = self.model.get_alignment_logits(encoder_outputs, features, mask)
            else:
                logits = self.model.get_word_timestamp_logits(features, mask)
        return self.align(texts, logits, inputs)

    def run(self, task: str, jobs: list[dict], audio: list) -> list[dict]:
        if task == "transcribe":
            return self.transcribe(audio)
        return self.forced_align(audio, [j["transcript"] for j in jobs])


def main(argv: list[str]) -> int:
    jobs_path, name = argv[0], argv[1]
    task = argv[2] if len(argv) > 2 else "transcribe"
    settings = json.loads(argv[3]) if len(argv) > 3 else {}
    if task not in TASKS:
        raise SystemExit(f"unknown task {task!r}; choose from {TASKS}")
    with open(jobs_path) as f:
        jobs = [json.loads(line) for line in f if line.strip()]

    import soundfile as sf

    out = sys.stdout
    failed = []

    def emit(rec: dict) -> None:
        if "error" in rec:
            failed.append(rec["item_id"])
        out.write(json.dumps(rec, ensure_ascii=False) + "\n")
        out.flush()

    # Durations decide the batches. A file that cannot be read fails here, alone.
    durations = {}
    for j in jobs:
        try:
            info = sf.info(j["audio_path"])
            durations[j["item_id"]] = info.frames / info.samplerate
        except Exception as e:
            emit({"item_id": j["item_id"], "error": f"{type(e).__name__}: {e}"[:300]})
    model = Model(name, settings)
    todo = []
    for j in jobs:
        if j["item_id"] not in durations:
            continue
        if task == "forced_align" and durations[j["item_id"]] > model.max_forced_s:
            emit({"item_id": j["item_id"], "error": f"longer than {model.max_forced_s:g} s, the longest "
                  "recording forced alignment takes in one chunk"})
            continue
        todo.append(j)
    # Stable sort: equal durations keep the order of the jobs file.
    todo.sort(key=lambda j: durations[j["item_id"]])

    batch_size = max(1, int(settings.get("batch_size") or 32))
    started = time.time()
    for start in range(0, len(todo), batch_size):
        batch = todo[start:start + batch_size]
        try:
            results = model.run(task, batch, [load_audio(j["audio_path"]) for j in batch])
            if len(results) != len(batch):
                raise RuntimeError(f"{len(results)} results for {len(batch)} items")
            pairs = list(zip(batch, results))
        except Exception:
            # One item at a time, so the failure stays with the item that caused it.
            pairs = []
            for j in batch:
                try:
                    pairs.append((j, model.run(task, [j], [load_audio(j["audio_path"])])[0]))
                except Exception as e:
                    emit({"item_id": j["item_id"], "error": f"{type(e).__name__}: {e}"[:300]})
        for j, result in pairs:
            emit(record(j["item_id"], result, task))
    torch = model.torch
    print(json.dumps({
        "items": len(jobs), "failed": len(failed), "seconds": round(time.time() - started, 1),
        "audio_hours": round(sum(durations.values()) / 3600, 3),
        "peak_gpu_gib": round(torch.cuda.max_memory_allocated() / 2**30, 2) if torch.cuda.is_available() else None,
    }), file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
