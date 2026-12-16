#!/usr/bin/env python3
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""Check an outside pull request that adds or updates a leaderboard row.

The pr-checklist workflow runs this from main, never from the pull request, so
it runs no code from a fork. It reads the PR's description and file list through
the GitHub API. When a row folder changes, every box of the description's
checklist must be ticked and the score table must hold a clean TIMIT or
Buckeye test cell, and every recipe the PR adds or changes that loads a
Hugging Face model must pin its `revision`. The script keeps one comment on the PR that lists what is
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
# a Hugging Face id, org/name, as a recipe's model; a local file (one with an extension) is no id
HF_ID = re.compile(r"""^\s*(?:model|model_id|repo_id|hf_repo)\s*:\s*['"]?([A-Za-z0-9][\w.-]*/[\w.-]+?)['"]?\s*(?:#.*)?$""", re.M)
# a recipe: the row folder's own config.yaml, or one under exps/<name>/
RECIPE = re.compile(r"evals/(?:aligners|timestamp_asrs)/([^/]+)/(?:exps/([^/]+)/)?config\.yaml$")
BOARD = re.compile(r"^\s*Board setting\s*:\s*(.+)$", re.M | re.I)
FILE = re.compile(r"\.(pt|pth|ckpt|bin|tf|safetensors|onnx|nemo|zip)$")


def unpinned(configs):
    """Recipes, {path: text}, that name a Hugging Face model and no revision."""
    return [f"`{p}` loads `{m}` from Hugging Face without a `revision:`. Pin the model's commit, so a rerun "
            "loads the same weights." for p, t in sorted(configs.items())
            for m in [x for x in HF_ID.findall(t) if not FILE.search(x)][:1]
            if not re.search(r"^\s*revision\s*:\s*\S", t, re.M)]


def _section(body, head):
    """The text under a `## ` heading, up to the next one, or None when the heading is gone."""
    i = body.find(head)
    if i < 0:
        return None
    rest = body[i + len(head):]
    j = rest.find("\n## ")
    return rest if j < 0 else rest[:j]


def missing(body, files, configs=None):
    """What the PR still lacks, one line each. Empty when it changes no row folder.
    configs holds the text of each recipe config.yaml the PR adds or changes."""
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
    return out + one_setting(body, files) + unpinned(configs or {})


def one_setting(body, files):
    """A row whose PR brings more than one recipe needs a `Board setting:` line naming one of them."""
    # ponytail: sees only the recipes the PR touches; a new exps/ next to an untouched config.yaml slips by
    rows = {}
    for f in files:
        m = RECIPE.match(f)
        if m:
            rows.setdefault(m[1], set()).add(m[2] or m[1])
    said = [re.findall(r"[\w.-]+", x) for x in BOARD.findall(re.sub(r"<!--.*?-->", "", body, flags=re.S))]
    return [f"The row `{row}` comes with {len(names)} recipes ({', '.join(f'`{n}`' for n in sorted(names))}). "
            "Add a line `Board setting: <name>` to the description naming the one for the board, chosen on the "
            "dev splits." for row, names in sorted(rows.items())
            if len(names) > 1 and not any(set(w) & names for w in said)]


def comment(items):
    if not items:
        return f"{MARK}\nEverything the checklist asks for is in place. Thank you. We rerun the recipe next."
    lines = "\n".join(f"- {x}" for x in items)
    return (f"{MARK}\nThank you for the pull request. **This check blocks the merge until every item below is "
            f"done.** Ticking a box is not enough where the item asks for content. The bot looks for the content."
            f"\n\n{lines}\n\n"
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
    changed = _gh(f"repos/{repo}/pulls/{n}/files", "--paginate", "--jq", '.[] | .status + " " + .filename',
                  must=True).split("\n")
    files = [x.split(" ", 1)[1] for x in changed if x]
    head = pr["head"]["repo"]["full_name"], pr["head"]["sha"]
    configs = {f: _gh(f"repos/{head[0]}/contents/{f}?ref={head[1]}", "-H", "Accept: application/vnd.github.raw",
                      must=True)   # read as text, never run
               for st, f in (x.split(" ", 1) for x in changed if x)
               if st != "removed" and ROW.match(f) and f.endswith("config.yaml")}
    items = missing(pr.get("body"), files, configs)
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
