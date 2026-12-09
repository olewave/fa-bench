# Copyright 2026 Cohere
# SPDX-License-Identifier: Apache-2.0

"""Cohere Transcribe 2.0: both registry entries, the worker's arguments and
records, and a real run of both tasks.

The worker is loaded from its recipe directory, which imports nothing heavy at
module level. The smoke tests run the LJSpeech clip the aligner tests use, and
skip until it is staged and evals/timestamp_asrs/cohere_transcribe/
download_and_install.sh has been run.
"""

import importlib.util
import json
import os
from pathlib import Path

import pytest
import soundfile as sf

from fabench.aligners import get_adapter
from fabench.config import AlignerSpec

REC = Path(__file__).resolve().parents[4] / "evals" / "timestamp_asrs" / "cohere_transcribe"
LJ = Path(os.environ.get("FABENCH_TEST_LJ_WAV", "data/LJSpeech-1.1/wavs/LJ001-0002.wav"))
LJ_TEXT = "in being comparatively modern"
built = pytest.mark.skipif(not (REC / "venv" / "bin" / "python").exists(),
                           reason="Cohere Transcribe venv not built")
staged = pytest.mark.skipif(not LJ.exists(), reason="LJSpeech sample not staged")


def _worker():
    spec = importlib.util.spec_from_file_location("cohere_transcribe_worker", REC / "worker.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _adapter(adapter="cohere_transcribe", **params):
    return get_adapter(AlignerSpec(
        name=adapter, adapter=adapter, enabled=True, modes=["A"],
        granularity=["word"], emits_confidence=False,
        params={"venv": str(REC / "venv"), **params}))


def test_one_checkpoint_two_tracks():
    asr, fa = _adapter(), _adapter("cohere_transcribe_fa")
    assert asr.ignores_transcript and not fa.ignores_transcript
    assert asr.granularity == fa.granularity == ("word",)
    assert asr.supports("A", "word") and not fa.supports("A", "phone")
    assert asr._extra_argv()[0] == "transcribe" and fa._extra_argv()[0] == "forced_align"


def test_every_setting_reaches_the_worker():
    settings = json.loads(_adapter()._extra_argv()[1])
    assert settings == {"batch_size": 32, "device": "cuda", "dtype": "bfloat16", "language": "en",
                        "revision": None, "timestamp_mode": "boundary_head", "transcript_mode": "verbatim"}
    pinned = json.loads(_adapter(revision="abc123", batch_size=4, device="cuda:1")._extra_argv()[1])
    assert (pinned["revision"], pinned["batch_size"], pinned["device"]) == ("abc123", 4, "cuda:1")


def test_the_recipes_pin_a_revision_and_share_one_venv():
    import yaml

    root = REC.parents[1]
    recipes = [REC / "config.yaml", REC / "exps/nano/config.yaml",
               root / "aligners/cohere_transcribe_fa/config.yaml",
               root / "aligners/cohere_transcribe_fa/exps/nano/config.yaml"]
    for path in recipes:
        params = yaml.safe_load(path.read_text())["params"]
        assert params["revision"], path
        assert (path.parent / params["venv"]).resolve() == (REC / "venv").resolve(), path


def test_records_keep_the_words_and_report_an_unplaced_utterance():
    w = _worker()
    placed = {"text": "Hello, world.", "alignment_error": None,
              "chunks": [{"text": "Hello,", "timestamp": (0.1, 0.4)}, {"text": "world.", "timestamp": (0.45, 0.9)}]}
    assert w.record("a", placed, "transcribe") == {
        "item_id": "a", "words": [["Hello,", 0.1, 0.4], ["world.", 0.45, 0.9]], "transcript": "Hello, world."}
    assert "transcript" not in w.record("a", placed, "forced_align")
    unplaced = {"text": "x", "chunks": [], "alignment_error": "Pieces outside the CTC vocabulary: ['x']."}
    assert w.record("b", unplaced, "forced_align")["error"].startswith("alignment: Pieces outside")
    assert w.record("c", {"text": "", "chunks": [], "alignment_error": None}, "transcribe")["words"] == []


@built
@staged
def test_decodes_the_words_in_order_inside_the_clip():
    out = _adapter().align(str(LJ), "")
    assert [w.label for w in out.words] == LJ_TEXT.split()
    dur = sf.info(str(LJ)).duration
    assert all(0 <= w.start <= w.end <= dur for w in out.words)
    assert [w.start for w in out.words] == sorted(w.start for w in out.words)


@built
@staged
def test_aligns_the_reference_inside_the_clip():
    out = _adapter("cohere_transcribe_fa").align(str(LJ), LJ_TEXT)
    assert [w.label for w in out.words] == LJ_TEXT.split()
    dur = sf.info(str(LJ)).duration
    assert all(0 <= w.start <= w.end <= dur for w in out.words)
