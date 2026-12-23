# Ciada

[Ciada](https://github.com/moglearn/ciada) takes a recording and its text and
returns when each word was said. It covers 102 languages with 21 MB of models
and runs on the CPU through ONNX Runtime.

A small speech model reads the audio, two small networks score where each sound
starts and ends, and a dynamic program picks the best sequence of edges for the
transcript. English spelling is read by a letter model taught from CMUdict, so
no pronunciation dictionary is needed at run time.

- **Modes.** A, from text. **Granularity.** Word.
- **Confidence.** Not reported.
- **Batch.** One clip at a time. The models load once per cell.

## Licence

The package and its models are Apache-2.0. The speech model is a smaller version
of ZIPA small, CC BY 4.0. No TIMIT or Buckeye audio was used in training. The
[training data page](https://github.com/moglearn/ciada/blob/main/docs/TRAINING-DATA.md)
lists every set, and `evals/aligners/ciada/data_use.yaml` is the maker's
statement.

## Requirements

`evals/aligners/ciada/download_and_install.sh` installs the pinned release from
PyPI into `evals/aligners/ciada/venv`. The models are inside the wheel.

## Config

```yaml
- name: ciada
  adapter: ciada
  enabled: true
  modes: [A]
  granularity: [word]
  params:
    venv: venv
    threads: 2
    file_edge: 0.1
    pause: 0.01
    timeout_s: null
```

## What the worker does

The worker passes the reference words to `ciada.align` with the language set to
`en`, then moves the edges with `Alignment.tightened(file_edge, pause)`: a first
or last word within 0.1 s of the end of the file is moved to it, and a word's
edge beside a pause moves 10 ms into the word. Both values were chosen on
Buckeye dev and TIMIT train speakers. The same two values run on every corpus
and condition. It writes one span per transcript token, in order. A word the package can't place gets no span and is
counted in `n_unplaced`.
