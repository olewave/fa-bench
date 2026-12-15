#!/usr/bin/env python3
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""Check an outside pull request that adds or updates a leaderboard row.

The pr-checklist workflow runs this from main, never from the pull request, so
it runs no code from a fork. It reads the PR's description and file list through
the GitHub API. When a row folder changes, every box of the description's
checklist must be ticked and the score table must hold a clean TIMIT or
Buckeye test cell. The script keeps one comment on the PR that lists what is
missing, labels the PR waiting-on-maker until nothing is, and fails while
anything is. The stale workflow closes a PR that keeps the label for 21 days.

    python tools/check_pr.py             in the workflow (GITHUB_EVENT_PATH, GH_TOKEN)
    python tools/check_pr.py BODY FILE   offline, BODY a file with the description
"""

import json
import os
import re
import subprocess
import sys

ROW = re.compile(r"evals/(aligners|timestamp_asrs)/[^/]+/")
MARK = "<!-- pr-checklist -->"
LABEL = "waiting-on-maker"
CHECKLIST = "## Adding or updating a leaderboard row?"
SCORES = "## Your scores"
RULES = "https://github.com/olewave/fa-bench/blob/main/docs/rules/board_rules.md"


def _section(body, head):
    """The text under a `## ` heading, up to the next one, or None when the heading is gone."""
    i = body.find(head)
    if i < 0:
        return None
    rest = body[i + len(head):]
    j = rest.find("\n## ")
    return rest if j < 0 else rest[:j]


def missing(body, files):
    """What the description still lacks, one line each. Empty when the PR changes no row folder."""
    if not any(ROW.match(f) for f in files):
        return []
    body = (body or "").replace("\r\n", "\n")
    out = []
    boxes = _section(body, CHECKLIST)
    if boxes is None or "- [" not in boxes:
        out.append(f"The checklist under \"{CHECKLIST[3:]}\" is gone. Copy it back from "
                   "`.github/pull_request_template.md` and tick each box.")
    else:
        out += [f"Not ticked yet. {m.strip()}" for m in re.findall(r"^\s*- \[ \]\s*(.+)$", boxes, re.M)]
    table = [ln.lower() for ln in (_section(body, SCORES) or "").splitlines()
             if ln.lstrip().startswith("|") and re.search(r"\d\.\d", ln)]
    # TIMIT needs an LDC licence, so a clean Buckeye test score alone is enough
    if not any(("timit" in ln or "buckeye" in ln) and "test" in ln and "clean" in ln for ln in table):
        out.append(f"The table under \"{SCORES[3:]}\" needs your score on a clean test cell, TIMIT core test or "
                   "Buckeye test, one row with the cell's name and its number.")
    return out


def comment(items):
    if not items:
        return f"{MARK}\nEverything the checklist asks for is in place. Thank you. We rerun the recipe next."
    lines = "\n".join(f"- {x}" for x in items)
    return (f"{MARK}\nThank you for the pull request. Before we rerun it, the description needs these.\n\n{lines}\n\n"
            f"Edit the description and this comment updates by itself. The board rules are at {RULES}. "
            f"A pull request labelled `{LABEL}` closes after 21 days without a change.")


def _gh(*args, data=None, must=False):
    r = subprocess.run(["gh", "api", *args], input=data, capture_output=True, text=True)
    if must and r.returncode:   # a failed read must not pass the PR
        sys.exit(f"gh api {args[0]} failed: {r.stderr.strip()}")
    return r.stdout


def main(argv):
    if len(argv) == 3:
        items = missing(open(argv[1]).read(), [argv[2]])
        print(comment(items))
        return 1 if items else 0
    pr = json.load(open(os.environ["GITHUB_EVENT_PATH"]))["pull_request"]
    repo, n = os.environ["GITHUB_REPOSITORY"], pr["number"]
    files = _gh(f"repos/{repo}/pulls/{n}/files", "--paginate", "--jq", ".[].filename", must=True).split()
    items = missing(pr.get("body"), files)
    ids = _gh(f"repos/{repo}/issues/{n}/comments", "--paginate", "--jq",
              f'.[] | select(.body | startswith("{MARK}")) | .id', must=True).split()
    if items or ids:   # no comment at all on a PR that never missed anything
        body = json.dumps({"body": comment(items)})
        if ids:
            _gh("-X", "PATCH", f"repos/{repo}/issues/comments/{ids[0]}", "--input", "-", data=body, must=True)
        else:
            _gh("-X", "POST", f"repos/{repo}/issues/{n}/comments", "--input", "-", data=body, must=True)
    if items:
        _gh("-X", "POST", f"repos/{repo}/labels", "-f", f"name={LABEL}", "-f", "color=fbca04")  # 422 once it exists
        _gh("-X", "POST", f"repos/{repo}/issues/{n}/labels", "-f", f"labels[]={LABEL}")
    else:
        _gh("-X", "DELETE", f"repos/{repo}/issues/{n}/labels/{LABEL}")
    print("\n".join(items) or "nothing missing")
    return 1 if items else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
