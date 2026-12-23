# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""The issue forms under .github/ISSUE_TEMPLATE hold what GitHub needs.

A form that breaks one of these rules drops out of the "New issue" chooser with no error anywhere."""

from pathlib import Path

import yaml

FORMS = sorted(p for p in (Path(__file__).resolve().parents[2] / ".github/ISSUE_TEMPLATE").glob("*.yml") if p.name != "config.yml")
TYPES = {"markdown", "input", "textarea", "dropdown", "checkboxes"}


def test_issue_forms():
    assert FORMS
    for p in FORMS:
        f = yaml.safe_load(p.read_text(encoding="utf-8"))
        assert f["name"] and f["description"], p.name
        fields = [e for e in f["body"] if e["type"] != "markdown"]
        assert fields, p.name                                     # a form of markdown alone is rejected
        ids = [e["id"] for e in fields]
        assert len(ids) == len(set(ids)), p.name
        for e in f["body"]:
            assert e["type"] in TYPES, (p.name, e["type"])
            a = e["attributes"]
            assert a["value"] if e["type"] == "markdown" else a["label"], p.name
            if e["type"] == "dropdown":
                assert len(a["options"]) == len(set(a["options"])) > 0, (p.name, e["id"])
            if e["type"] == "checkboxes":
                assert all(o["label"] for o in a["options"]), (p.name, e["id"])
