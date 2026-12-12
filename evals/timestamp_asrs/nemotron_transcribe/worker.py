#!/usr/bin/env python
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Nemotron 3.5 Transcribe batch worker, runs in its OWN interpreter.

Follows the model card's word timestamp recipe in transformers: the speaker
tagged prompt, greedy decoding with thinking off, return_word_timestamp_logits,
then processor.align_word_timestamps with the diarization logits. The card's
generation-loop guardrail is applied to the text before alignment, as NVIDIA
does for its reported transcription results. The model loads once per batch
file.

Protocol: JSONL jobs on argv[1] -> JSONL results on stdout.
    in : {"item_id":..., "audio_path":...}          # NO transcript: this is ASR
    out: {"item_id":..., "words":[[text,start,end],...]} | {"item_id":..., "error":...}
"""
import json
import os
import re
import sys

import soundfile as sf
import torch
import torchaudio
from huggingface_hub import snapshot_download
from transformers import AutoModelForMultimodalLM, AutoProcessor

# Model card, "Prompt Recommendations", row "Speaker attribution / word timestamps".
PROMPT = ("Transcribe this audio with punctuation and capitalization. Include all spoken words and verbal "
          "fillers. Write numbers in their standard written form. Put speaker tags <spk:0> <spk:1> <spk:2> "
          "<spk:3> on the transcription.")
# Model card, "Generation-Loop Guardrail" (Apache-2.0, adapted from Qwen3-ASR).
CHAR_RUN = re.compile(r"(.)\1{20,}", re.DOTALL)
BLOCK_RUN = re.compile(r"(.{1,4096}?)\1{19,}", re.DOTALL)
BATCH = int(os.environ.get("NEMOTRON_BATCH", "8"))
MAX_NEW_TOKENS = 1024
# The Hugging Face commit the recipe pins (config.yaml params.env), None for the latest.
REVISION = os.environ.get("NEMOTRON_REVISION") or None


def cleanup_generation_loops(text: str) -> str:
    text = CHAR_RUN.sub(lambda m: m.group(1), text)
    return BLOCK_RUN.sub(lambda m: m.group(1), text)


def load(path: str, sr: int):
    a, r = sf.read(path, dtype="float32", always_2d=True)
    a = torch.from_numpy(a.mean(1))
    return (a if r == sr else torchaudio.functional.resample(a, r, sr)).numpy()


def main() -> int:
    with open(sys.argv[1]) as f:
        jobs = [json.loads(l) for l in f if l.strip()]
    name = sys.argv[2] if len(sys.argv) > 2 else "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B"
    # Load from the local snapshot folder. By repo name, transformers 5.27.1 fails to find the
    # alignment_tokenizer/ subfolder offline and silently falls back to the 131k chat tokenizer,
    # whose ids lie outside the CTC head, so most words could not be aligned.
    path = name if os.path.isdir(name) else snapshot_download(name, revision=REVISION)
    processor = AutoProcessor.from_pretrained(path)
    assert len(processor.alignment_tokenizer) < 100_000, "alignment_tokenizer/ did not load"
    model = AutoModelForMultimodalLM.from_pretrained(path, device_map="auto", dtype=torch.bfloat16).eval()
    sr = processor.feature_extractor.sampling_rate
    out = sys.stdout
    for b in range(0, len(jobs), BATCH):
        chunk = jobs[b:b + BATCH]
        try:
            audio = [load(j["audio_path"], sr) for j in chunk]
            inputs = processor.apply_transcription_request(audio, prompt=PROMPT).to(model.device)
            with torch.inference_mode():
                g = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False,
                                   return_word_timestamp_logits=True)
            texts = processor.decode(g.sequences[:, inputs.input_ids.shape[1]:], skip_special_tokens=False)
            texts = [cleanup_generation_loops(t) for t in texts]
        except Exception as e:
            for j in chunk:
                out.write(json.dumps({"item_id": j["item_id"], "error": f"generate: {str(e)[:300]}"}) + "\n")
            out.flush()
            continue
        for i, j in enumerate(chunk):
            try:
                ts = processor.align_word_timestamps(
                    texts[i], g.word_timestamp_logits[i:i + 1], inputs.input_features_mask[i:i + 1],
                    g.speaker_logits[i:i + 1] if g.speaker_logits is not None else None)
                words = [[w["text"], float(w["timestamp"][0]), float(w["timestamp"][1])] for w in ts["chunks"]]
                out.write(json.dumps({"item_id": j["item_id"], "words": words}) + "\n")
            except Exception as e:
                out.write(json.dumps({"item_id": j["item_id"], "error": f"align: {str(e)[:200]} | text: {texts[i][:300]!r}"}) + "\n")
        out.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
