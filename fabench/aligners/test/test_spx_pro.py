# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

"""Test the SPX recipe without the model or GPU dependencies."""

import json
import runpy
from pathlib import Path
from types import SimpleNamespace

import yaml

from fabench.aligners import get_adapter
from fabench.config import AlignerSpec

RECIPE = Path(__file__).resolve().parents[3] / "evals" / "aligners" / "spx_pro"


def test_spx_recipe(tmp_path):
    config = yaml.safe_load((RECIPE / "config.yaml").read_text())
    python = tmp_path / "bin" / "python"
    python.parent.mkdir()
    python.touch()
    config["params"].update(venv=str(tmp_path), worker=str(RECIPE / "worker.py"))
    adapter = get_adapter(AlignerSpec(**config))
    assert adapter.source == "orthographic"
    assert adapter.granularity == ("word",)
    assert adapter._extra_argv() == ["auto"]


def test_spx_batches_and_errors(capsys):
    run = runpy.run_path(str(RECIPE / "worker.py"))["run"]
    calls = []

    def info(path):
        if path == "missing":
            raise OSError("missing")
        return SimpleNamespace(duration=2 if path == "a" else 1)

    def align_batch(paths, texts, languages, batch_size):
        print("model output")
        calls.append(paths)
        assert languages == ["en"] * len(paths)
        assert batch_size == 8
        if "d" in paths:
            raise ValueError("failed")
        return [{"words": [{"word": t, "start": 0, "end": 1}]} for t in texts]

    jobs = [json.dumps({"item_id": k, "audio_path": k, "transcript": k.upper()})
            for k in ["missing", *"jihgfedcba"]]
    results = list(run(SimpleNamespace(align_batch=align_batch), jobs, info))
    assert calls[0] == list("bcdefghi")
    assert calls[-1] == ["j", "a"]
    assert len(results) == 11
    by_id = {r["item_id"]: r for r in results}
    assert "OSError" in by_id["missing"]["error"]
    assert "ValueError" in by_id["d"]["error"]
    for key in "abcefghij":
        assert by_id[key]["words"] == [[key.upper(), 0, 1]]
    assert not capsys.readouterr().out
