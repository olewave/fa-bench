# FuseAlign (fusealign_hub)

FuseAlign as Zyphra packages it in
[`fusealign-multilingual`](https://github.com/Zyphra/fusealign-multilingual):
multilingual v2, the multilingual noisy student fine-tuned on hand-segmented
Dutch and merged back into it. It is not a CTC
model. A joint audio/text transformer reads the waveform and the UTF-8 bytes of
the transcript and predicts, per word, a start and an end on a 1 ms grid plus a
presence probability.

- **Modes.** A, from text. **Granularity.** Word.
- **Confidence.** One per word, the presence probability.
- **Batch.** Yes. The model loads once per cell, and clips share batched forwards.

## Licence

The `fusealign-multilingual` package is Apache-2.0. The checkpoint
[`Zyphra/zyphra-fusealign-v2`](https://huggingface.co/Zyphra/zyphra-fusealign-v2)
is Apache-2.0, including the frozen text encoder of Dia it carries. The model
card describes the training data: the multilingual noisy student, trained on
about 25,000 h in 73 languages, then fine-tuned on six speakers (3.8 h) of the
IFA Spoken Language Corpus, hand-segmented Dutch distributed under the GPL, and
merged back into the noisy student by WiSE-FT. None of this data, nor the data
of the checkpoints it was trained from, is TIMIT or Buckeye audio; TIMIT's
prompt sentences appear only as read by other speakers in a TTS corpus.
`evals/aligners/fusealign_hub/data_use.yaml` is the maker's statement.

## Requirements

`evals/aligners/fusealign_hub/download_and_install.sh` builds the tool's own
environment under `venv`, from the package at a pinned commit with the
package's own dependency pins, and fetches the checkpoint at a pinned revision
into the Hugging Face cache. The worker then runs offline.

## Config

```yaml
- name: fusealign_hub
  adapter: fusealign_hub
  enabled: true
  modes: [A]
  granularity: [word]
  params:
    venv: venv
    model: Zyphra/zyphra-fusealign-v2
    revision: 4aec425eaa73a71c431a468bb347fee474509691
    checkpoint: fusealign-multilingual-v2.safetensors
    device: cuda
    batch_size: 64
    unplaced: fallback
```

## What the worker does

The worker calls the package's `align_batch` with the reference transcript as
given. The package returns one entry per whitespace token, and the worker
writes them back in order, with the presence probability as each word's
confidence.

A word the model does not place, with presence under 0.1, keeps the package's
uniform fallback interval under `unplaced: fallback`, the shipped behaviour.
`unplaced: drop`, the recipe in `exps/drop/`, leaves it out instead. Either way
the hyp record counts them in `n_unplaced`.

Clips over 30 s or transcripts over 1,022 bytes would take the package's
long-form path, which runs Whisper. No clip in the scored cells reaches either
limit.
