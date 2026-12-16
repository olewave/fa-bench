# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""tools/check_pr.py, the checklist gate for outside pull requests that add or update a row."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("check_pr", ROOT / "tools/check_pr.py")
cp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cp)
TEMPLATE = (ROOT / ".github/pull_request_template.md").read_text()
ROW = ["evals/aligners/x/config.yaml"]
SCORES = "\n| Cell | F1 |\n|---|---|\n| TIMIT core test, clean | 0.714 |\n| Buckeye test, clean | 0.716 |\n"


def test_untouched_template_lists_every_box_and_the_score():
    items = cp.missing(TEMPLATE, ROW)
    assert sum(i.startswith("Not ticked") for i in items) == TEMPLATE.count("- [ ]") > 0
    assert sum("needs your score" in i for i in items) == 1


def test_filled_description_passes():
    body = TEMPLATE.replace("- [ ]", "- [x]")
    assert cp.missing(body + SCORES, ROW) == []
    assert cp.missing(body + "\n| Buckeye test, clean | 0.716 |\n", ROW) == []   # no TIMIT licence
    assert cp.missing(body + "\n| TIMIT | core_test | clean | 0.707 |\n", ROW) == []   # one column per field


def test_no_row_folder_no_checks():
    assert cp.missing("", ["README.md", "evals/README.md"]) == []


def test_deleted_checklist_is_named():
    assert any("is gone" in i for i in cp.missing("## Your scores" + SCORES, ROW))


def test_a_recipe_pins_its_hugging_face_model():
    unpinned = cp.unpinned
    hf = "model: org/some-model   # the maker's model\n"
    assert len(unpinned({"evals/aligners/x/config.yaml": hf})) == 1
    assert unpinned({"evals/aligners/x/config.yaml": hf + "revision: a4d58de4\n"}) == []
    assert unpinned({"evals/aligners/x/config.yaml": "model: pretrained_models/x.pt\nmodel: en-US\n"}) == []


def test_two_recipes_need_a_board_setting():
    body = TEMPLATE.replace("- [ ]", "- [x]") + SCORES
    two = ["evals/aligners/x/config.yaml", "evals/aligners/x/exps/robust/config.yaml"]
    assert any("Board setting" in i for i in cp.missing(body, two))
    assert cp.missing(body.replace("Board setting: <!--", "Board setting: robust <!--"), two) == []
    assert cp.missing(body, two[:1]) == []   # one recipe, nothing to name
