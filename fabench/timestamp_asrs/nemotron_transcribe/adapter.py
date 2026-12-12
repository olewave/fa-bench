# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""NVIDIA Nemotron 3.5 Transcribe 30B-A4B, a speech LLM with word timestamps.

https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B

A mixture-of-experts language model (about 4.3B parameters active) writes the
transcript. A CTC head on the audio encoder then force-aligns the generated
words to the audio, and a diarization head snaps them to the speaker's active
frames. So the times come from the model's own head, after decoding.

NOT a forced aligner, it ignores the reference transcript. See
fabench/timestamp_asrs/subprocess_asr.py.

frame_s MEASURED at 80 ms. The CTC head's nominal frame is 40 ms, the 80 ms
encoder frame upsampled by 2 (config word_timestamp_config.upsampling_factor,
and NVIDIA's technical report, section 4.9, "40 ms acoustic frames"). On TIMIT
core test, though, 1,117 of 1,125 gaps between interior word starts are even
multiples of 40 ms, so in practice the words land on an 80 ms grid. The first
word's start and the last word's end are snapped to the diarization head's
10 ms speaker activity, so they fall off that grid.

This runs the transformers port of the aligner, as the model card's
transformers example does. NVIDIA's own vLLM middleware in NeMo is the other
documented path and was not run here.
"""
from fabench.timestamp_asrs.subprocess_asr import SubprocessTimestampASR


class NemotronTranscribe(SubprocessTimestampASR):
    default_model = "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B"
    frame_s = 0.080
