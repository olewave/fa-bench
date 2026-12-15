#!/usr/bin/env python3
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0
"""Check the makers' training-data statements of leaderboard rows (docs/rules/data_use.md).

Each row's folder, evals/aligners/<system>/ or evals/timestamp_asrs/<system>/,
holds data_use.yaml, the maker's statement. A row folder not in NO_STATEMENT
must hold one, so a maker's pull request that adds a row fails CI until its
data_use.yaml is filled in. Every file must follow
docs/rules/templates/data_use.yaml. Olewave's review of each row is published
on olewave.com, outside this repository.

    python tools/check_data_use.py           check the repository
    python tools/check_data_use.py FILE ...  check single files

The test job runs this through fabench/test/test_data_use.py, so it is a merge
gate without a workflow change.
"""

import datetime as dt
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TRACKS = ("evals/aligners", "evals/timestamp_asrs")
MAKER = "data_use.yaml"
ANSWERS = {"yes", "no", "not disclosed"}
QUESTIONS = ("train", "dev", "test_training", "test_tuning")
STATEMENT = ("To the best of my knowledge these answers are true for the version above. "
             "I will update this file when a new version changes them.")

#: Row folders without a maker's statement: those on main before the rule (2026-12), and
#: rows Olewave adds for a maker that files none. Their answers rest on Olewave's review
#: alone. Remove a name when its maker files data_use.yaml, so the list only shrinks.
NO_STATEMENT = {
    # evals/aligners
    "charsiu", "crisperwhisper_fa", "elevenlabs_fa", "falcon", "fusealign_hub",
    "maps", "mfa", "mms_fa", "nemo_fa", "neufa", "nyra_fa", "olign", "olign_v1",
    "pocketsphinx", "qwen3_fa", "rumblex", "stable_ts", "torchaudio_fa", "unity2", "whisperx",
    # evals/timestamp_asrs
    "assemblyai", "aws_transcribe", "azure_speech", "crisperwhisper", "deepgram", "elevenlabs",
    "google_stt", "granite_speech_plus", "ibm", "olign_v1_asr", "parakeet_tdt", "qwen3_asr",
    "speechmatics", "torchaudio_asr", "whisper3", "whisper_ts", "whisperx_asr",
}


def _answer(v):
    """YAML reads an unquoted yes / no as a boolean. Map it back."""
    return {True: "yes", False: "no"}.get(v, v) if isinstance(v, bool) else v


def _text(d, key, where, errs):
    v = d.get(key)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        v = str(v)
    if not isinstance(v, str) or not v.strip() or re.search(r"<[^>]+>", v):
        errs.append(f"{where}{key} must be filled in")
        return None
    return v


def _date(d, where, errs):
    v = d.get("date")
    if isinstance(v, dt.date):
        return
    try:
        dt.date.fromisoformat(str(v))
    except ValueError:
        errs.append(f"{where}date must be YYYY-MM-DD, got {v!r}")


def _dataset_key(key, errs):
    if not re.fullmatch(r"[a-z]{2,3}/[a-z0-9_]+", str(key)) or not (ROOT / "datasets/languages" / str(key)).is_dir():
        errs.append(f"datasets: {key!r} is not a folder under datasets/languages/")
        return False
    return True


def _board_datasets(lang):
    """The datasets the board scores in one language: the enabled gold corpora of
    datasets/languages/<lang>/config.yaml."""
    cfg = ROOT / "datasets/languages" / lang / "config.yaml"
    gold = ((yaml.safe_load(cfg.read_text()) or {}).get("gold") or {}) if cfg.exists() else {}
    return {f"{lang}/{c}" for c, v in gold.items() if (v or {}).get("enabled", True)}


def _datasets(d, errs):
    """{dataset: {split: entry}} after the checks every dataset entry shares.

    A dataset takes four question entries, or one entry for all four when that
    answer is no or not disclosed. A yes always goes per question, with its files.
    A file that answers for a language answers for every dataset the board
    scores in it, so a Japanese-only system answers ja/... and never en/....
    """
    datasets = d.get("datasets")
    if not isinstance(datasets, dict) or not datasets:
        errs.append("datasets must hold at least one dataset")
        return {}
    out = {}
    for key, v in datasets.items():
        if not _dataset_key(key, errs):
            continue
        if isinstance(v, dict) and "answer" in v:
            if _answer(v["answer"]) == "yes":
                errs.append(f"datasets.{key}: a yes goes per question, with its files")
                continue
            v = {s: v for s in QUESTIONS}
        if not isinstance(v, dict) or set(v) != set(QUESTIONS):
            errs.append(f"datasets.{key} must answer {', '.join(QUESTIONS)}, or give one answer for all four")
            continue
        out[key] = {s: v[s] if isinstance(v[s], dict) else {} for s in QUESTIONS}
    # ponytail: the repo doesn't record which languages a row is scored in, so a
    # file that skips a whole language passes here. The PR review catches that.
    for lang in sorted({str(k).split("/")[0] for k in datasets}):
        for key in sorted(_board_datasets(lang) - set(datasets)):
            errs.append(f"datasets.{key} is missing. The board scores every {lang} row on it")
    return out


def check_maker(d):
    errs = []
    if not isinstance(d, dict):
        return ["the file must be a YAML mapping"]
    for k in ("system", "version", "maker", "filled_by"):
        _text(d, k, "", errs)
    _date(d, "", errs)
    sources = d.get("sources")
    if not isinstance(sources, dict) or not sources:
        errs.append("sources must name at least one source")
        sources = {}
    for name, link in sources.items():
        if not (isinstance(link, str) and (re.match(r"https?://\S+$", link) or link == "this file")):
            errs.append(f"sources.{name} must be a link or \"this file\", got {link!r}")
    datasets = _datasets(d, errs)
    # A maker knows its own data, so its answers are yes or no. Not disclosed is for Olewave's
    # files from public pages, or for a part the maker didn't build, named in a note.
    # ponytail: "Olewave" in filled_by is taken on trust; the PR review sees who filed it.
    by_maker = "olewave" not in str(d.get("filled_by", "")).lower()
    for key, splits in datasets.items():
        for s in QUESTIONS:
            a = splits[s]
            ans, where = _answer(a.get("answer")), f"datasets.{key}.{s}."
            if ans not in ANSWERS:
                errs.append(f"{where}answer must be yes, no or not disclosed, got {a.get('answer')!r}")
                continue
            if ans != "not disclosed" and a.get("source") not in sources:
                errs.append(f"{where}source must name one of sources ({', '.join(sources) or 'none'})")
            if ans == "yes":
                _text(a, "files", where, errs)
            if ans == "not disclosed" and by_maker and not str(a.get("note") or "").strip():
                errs.append(f"{where}answer: a maker answers yes or no. Not disclosed needs a note naming "
                            "the part whose data you can't see, such as another lab's base model")
    settings = d.get("settings_chosen") or []
    if not isinstance(settings, list):
        errs.append("settings_chosen must be a list")
        settings = []
    for i, st in enumerate(settings):
        where = f"settings_chosen[{i}]."
        if not isinstance(st, dict):
            errs.append(f"{where[:-1]} must be a mapping")
            continue
        for k in ("setting", "value", "score"):
            _text(st, k, where, errs)
        if st.get("source") not in sources:
            errs.append(f"{where}source must name one of sources")
        for c in st.get("chosen_on") or [None]:
            m = re.fullmatch(r"([a-z]{2,3}/[a-z0-9_]+)/(train|dev|test)", str(c))
            if not m:
                errs.append(f"{where}chosen_on entries look like en/timit/dev, got {c!r}")
            elif m[2] == "test" and _answer(datasets.get(m[1], {}).get("test_tuning", {}).get("answer")) != "yes":
                errs.append(f"{where}chose a setting on {c}, so datasets.{m[1]}.test_tuning.answer must be yes")
    if " ".join(str(d.get("statement", "")).split()) != STATEMENT:
        errs.append("statement must keep the template's text")
    return errs


def check_file(path):
    try:
        d = yaml.safe_load(Path(path).read_text())
    except yaml.YAMLError as e:
        return [f"not valid YAML: {e}"]
    return check_maker(d)


def check_repo(root=ROOT):
    """Every error in the repository, as 'path: message'."""
    out = []
    for track in TRACKS:
        for row in sorted(p for p in (root / track).iterdir() if (p / "config.yaml").is_file()):
            if "_on_" in row.name:
                continue  # Olewave's cascades are not rows. A folder without config.yaml is test or run output
            f = row / MAKER
            if f.exists():
                out += [f"{f.relative_to(root)}: {e}" for e in check_file(f)]
            elif row.name not in NO_STATEMENT:
                out.append(f"{row.relative_to(root)}: a new row needs {MAKER} from its maker "
                           f"(copy docs/rules/templates/{MAKER})")
    return out


def main(argv):
    errs = [f"{f}: {e}" for f in argv for e in check_file(f)] if argv else check_repo()
    for e in errs:
        print(e)
    print(f"{len(errs)} problem(s)" if errs else "data_use files OK")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
