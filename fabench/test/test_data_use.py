# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""tools/check_data_use.py, the merge gate for rows' training-data statements."""

import importlib.util
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("check_data_use", ROOT / "tools/check_data_use.py")
cdu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cdu)
TEMPLATES = ROOT / "docs/rules/templates"

FILLED = {
    "system": "Example Aligner", "version": "1.0.0", "maker": "Example Lab",
    "filled_by": "A. Maker (@amaker)", "date": "2026-12-05",
    "sources": {"model_card": "https://example.org/model", "pr": "this file"},
    "datasets": {
        "en/timit": {"train": {"answer": "yes", "source": "model_card", "files": "all of train.list"},
                     "dev": {"answer": "no", "source": "model_card"},
                     "test_training": {"answer": "no", "source": "pr"},
                     "test_tuning": {"answer": "no", "source": "pr"}},
        "en/buckeye": {q: {"answer": "not disclosed", "note": "The base model's maker lists no data."}
                       for q in ("train", "dev", "test_training", "test_tuning")},
    },
    "settings_chosen": [{"setting": "beam", "value": 10, "chosen_on": ["en/timit/dev"],
                         "score": "word boundary F1 at 20 ms", "source": "pr"}],
    "statement": cdu.STATEMENT,
}


def test_repository_passes():
    assert cdu.check_repo() == []


def test_unfilled_templates_fail():
    assert cdu.check_file(TEMPLATES / "data_use.yaml")


def test_filled_statement_passes(tmp_path):
    f = tmp_path / "data_use.yaml"
    f.write_text(yaml.safe_dump(FILLED, sort_keys=False))
    assert cdu.check_file(f) == []


def test_setting_chosen_on_test_needs_a_yes():
    d = {**FILLED, "settings_chosen": [{**FILLED["settings_chosen"][0], "chosen_on": ["en/timit/test"]}]}
    assert any("test_tuning.answer must be yes" in e for e in cdu.check_maker(d))


def test_unused_dataset_takes_one_line_but_a_yes_does_not():
    d = {**FILLED, "datasets": {**FILLED["datasets"], "en/buckeye": {"answer": "no", "source": "model_card"}}}
    assert cdu.check_maker(d) == []
    d["datasets"]["en/buckeye"] = {"answer": "yes", "source": "model_card", "files": "all"}
    assert any("a yes goes per question" in e for e in cdu.check_maker(d))


def test_a_language_needs_all_its_datasets():
    d = {**FILLED, "datasets": {"en/timit": FILLED["datasets"]["en/timit"]}}
    assert any("en/buckeye is missing" in e for e in cdu.check_maker(d))


def test_new_row_without_a_file_fails(tmp_path):
    for t in cdu.TRACKS:
        (tmp_path / t).mkdir(parents=True)
    for row in ("new_aligner", "mfa", "mfa_on_qwen3asr"):  # new, legacy, Olewave's cascade
        (tmp_path / "evals/aligners" / row).mkdir()
        (tmp_path / "evals/aligners" / row / "config.yaml").write_text("name: x\n")
    (tmp_path / "evals/aligners/toy/en").mkdir(parents=True)  # test output, no config.yaml
    errs = cdu.check_repo(tmp_path)
    assert len(errs) == 1 and errs[0].startswith("evals/aligners/new_aligner: a new row needs data_use.yaml")


def test_a_maker_answers_yes_or_no():
    d = {**FILLED, "datasets": {**FILLED["datasets"], "en/buckeye": {"answer": "not disclosed"}}}
    assert any("a maker answers yes or no" in e for e in cdu.check_maker(d))
    assert cdu.check_maker({**d, "filled_by": "Wei Chu (@weiwchu), Olewave, from public pages"}) == []
