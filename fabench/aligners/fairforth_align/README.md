# Fairforth Align

A 20M-parameter multilingual CTC aligner over characters. The `fairforth-align`
package runs its 27 MB int8 ONNX export on CPU, with no PyTorch.

- **Modes.** A, from text. **Granularity.** Word.
- **Confidence.** None.
- **Batch.** Yes. The model loads once per cell.

## Licence

The `fairforth-align` package and the model
[`Fairforth/align-20m-v2`](https://huggingface.co/Fairforth/align-20m-v2) are
Apache-2.0.

## Requirements

`evals/aligners/fairforth_align/download_and_install.sh` builds the tool's own
environment under `venv` and fetches the model at the pinned revision. It needs
no GPU.

## Config

```yaml
- name: fairforth_align
  adapter: fairforth_align
  enabled: true
  modes: [A]
  granularity: [word]
  params:
    venv: venv
    model: Fairforth/align-20m-v2
    revision: aeb0ac66ade0cf63d1bb69626f659c6406afd1f5
```

## What the worker does

It passes the audio file and the reference transcript to the package as they
are, with `unit="word"`. The package returns one span per whitespace-separated
word, in order, so the times go back under the reference labels.
