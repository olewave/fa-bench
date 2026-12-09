# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Yarn Quebec forced alignment, with the network stubbed so nothing is billed."""
from __future__ import annotations

import wave
from pathlib import Path

import pytest

from fabench.aligners.base import AlignerError, BatchItem
from fabench.aligners.quebec import Quebec
from fabench.timestamp_asrs.cloud import http as H
from fabench.timestamp_asrs.cloud import providers as P

RESPONSE = {
    "duration": 1.0,
    "words": [
        {"text": "Hello,", "start": 0.10, "end": 0.42},
        {"text": "there's.", "start": 0.42, "end": 0.89},
    ],
    "cost_usd": 0.000044,
    "balance_usd": 9.999956,
    "timings": {"total": 0.72},
}


@pytest.fixture
def audio(tmp_path):
    path = tmp_path / "a.wav"
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\0\0" * 16000)
    return str(path)


def _make(tmp_path, monkeypatch, **params):
    monkeypatch.setenv("QUEBEC_API_KEY", "qb_1_secret")
    a = Quebec("quebec", {"cache_dir": str(tmp_path / "cache"), "concurrency": 2, **params})
    a.load()
    return a


def _recording(calls):
    def fake(url, **kw):
        calls.append({"url": url, **kw})
        return RESPONSE
    return fake


def test_sends_the_transcript_to_quebec_align(audio, tmp_path, monkeypatch):
    calls: list = []
    monkeypatch.setattr(P, "request_json", _recording(calls))
    out = _make(tmp_path, monkeypatch).align(audio, "Hello, there's.")
    (c,) = calls
    assert c["url"] == "https://quebec.yarn.so/align"
    assert c["headers"]["Authorization"] == "Bearer qb_1_secret"
    assert b'name="text"' in c["data"] and b"Hello, there's." in c["data"]
    assert b'name="file"' in c["data"]
    assert [(w.label, w.start, w.end) for w in out.words] == [
        ("hello", 0.10, 0.42),
        ("there's", 0.42, 0.89),
    ]
    assert all(w.conf is None for w in out.words)
    assert out.meta["cost_usd"] == pytest.approx(0.000044)


def test_refuses_to_run_without_a_transcript(audio, tmp_path, monkeypatch):
    calls: list = []
    monkeypatch.setattr(P, "request_json", _recording(calls))
    with pytest.raises(AlignerError, match="needs the reference transcript"):
        _make(tmp_path, monkeypatch).align(audio, "  ")
    assert calls == []


def test_the_transcript_is_part_of_the_cache_key(audio, tmp_path, monkeypatch):
    calls: list = []
    monkeypatch.setattr(P, "request_json", _recording(calls))
    a = _make(tmp_path, monkeypatch)
    first = a.align(audio, "hello world")
    again = a.align(audio, "hello   world")
    assert len(calls) == 1 and first.meta["cached"] is False and again.meta["cached"] is True
    a.align(audio, "hello there")
    assert len(calls) == 2


def test_max_calls_zero_bills_nothing(audio, tmp_path, monkeypatch):
    calls: list = []
    monkeypatch.setattr(P, "request_json", _recording(calls))
    with pytest.raises(AlignerError, match="max_calls"):
        _make(tmp_path, monkeypatch, max_calls=0).align(audio, "hello world")
    assert calls == []


def test_a_batch_sends_each_items_own_transcript(audio, tmp_path, monkeypatch):
    calls: list = []
    monkeypatch.setattr(P, "request_json", _recording(calls))
    monkeypatch.setattr(H, "probe_connect", lambda *a, **kw: 0.02)
    items = [BatchItem("a", audio, "hello world"), BatchItem("b", audio, "good night")]
    out = _make(tmp_path, monkeypatch).align_corpus(items)
    assert set(out) == {"a", "b"}
    sent = sorted(next(t for t in (b"hello world", b"good night") if t in c["data"])
                  for c in calls)
    assert sent == [b"good night", b"hello world"]


def test_insufficient_balance_halts_the_batch(audio, tmp_path, monkeypatch):
    calls = 0

    def fail_balance(url, **kw):
        nonlocal calls
        calls += 1
        raise H.CloudASRError('HTTP 402: b\'{"error":{"code":"insufficient_balance"}}\'')

    monkeypatch.setattr(P, "request_json", fail_balance)
    monkeypatch.setattr(H, "probe_connect", lambda *a, **kw: 0.02)
    items = [BatchItem(f"u{i}", audio, f"word {i}") for i in range(6)]
    out = _make(tmp_path, monkeypatch, concurrency=1).align_corpus(items)
    assert out == {}
    assert calls == 1


def test_it_is_filed_under_track_1():
    from fabench.paths import tool_kind
    root = Path(__file__).resolve().parents[4]
    assert tool_kind(root, "quebec") == "aligners"
    assert Quebec.ignores_transcript is False
    assert Quebec.sends_transcript is True
