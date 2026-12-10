# BFA aligner

Bournemouth Forced Aligner, a neural aligner. From 2.0.0 it runs CUPE-3 / mbfa
acoustic models at 5 ms frames with a segmental Viterbi decoder; 1.x was
CUPE-2 + CTC. It is text-driven and phonemizes the transcript itself, with
espeak-ng for the ph66 models and a ByT5 G2P for the std ones. It is one of
the MFA-2026 paper's Table 5 baselines.

- **Modes.** A. **Granularity.** Word and phone. **Confidence.** Yes.
- **Version.** 2.2.0, pinned in `evals/aligners/bfa/download_and_install.sh`.

## Install

```bash
evals/aligners/bfa/download_and_install.sh   # its own environment, pinned
```

## Config

```yaml
- name: bfa
  adapter: bfa
  enabled: true
  modes: [A]
  granularity: [word, phone]
  params:
    preset: en-us
    model: CUPE-3-en
    nonspeech: drop
    boundary_bonus_weight: 0
    device: cuda
```

- `model` is a BFA model name. `CUPE-3-en` is the English-only ph66 model and
  the board row. Leaving it out takes the preset's model, which for `en-us` is
  `mbfa-latin` (std set). `evals/aligners/bfa/exps/mbfa_latin/` runs that one
  as `bfa_mbfa_latin`, off the board.
- `nonspeech` handles the entries BFA (from 2.1.0) inserts over gaps the
  transcript does not cover (clip edges, pauses between words), labelled `SIL`
  or `noise` and marked `inserted: true`. `drop` (default) removes them; `sil`
  keeps them, all as `SIL`.
- `boundary_bonus_weight` is given to `BFA(boundary_bonus_weight=...)`. The
  `bfa` row sets 0, which turns BFA's onset bonus off; BFA's default is 15.
  Leaving it out keeps BFA's default. Every other decoder setting is BFA's
  default, including the VAD from 2.2.0.

Phones are IPA, so the normalization source is `ipa`. The `-` that espeak
emits between words is deleted by that table.
