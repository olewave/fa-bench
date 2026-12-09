# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Yarn Quebec forced alignment. Audio and the reference transcript go in, and
word times come out. TRACK 1, word tier, commercial.

Calls POST https://quebec.yarn.so/align as a multipart upload with the audio
file and plain-text transcript. Everything that makes a paid endpoint safe to
run comes from CloudASR: response caching keyed by audio + transcript, spend
capping (`max_calls`), credentials from `.fabench.env` (`QUEBEC_API_KEY`),
per-request latency measurement, retry/backoff on 429/5xx, and immediate halt
on HTTP 402 `insufficient_balance`.
"""
from fabench.timestamp_asrs.cloud.adapter import CloudASR


class Quebec(CloudASR):
    """POST https://quebec.yarn.so/align with audio and the reference transcript."""

    provider = "quebec"
    default_model = "align"
    ignores_transcript = False
    sends_transcript = True
    #: Quebec returns word start and end times in seconds with no confidence field.
    emits_confidence = False
