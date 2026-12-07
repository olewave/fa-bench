# nyra forced aligner

A forced aligner from nyra labs. It puts the features of a shared XLS-R encoder
under a triphone GMM-HMM per language and adds units for fillers and vocal
events. Package 0.3 covers 16 languages, and FA-Bench runs English.

- **Modes.** A, from text. **Granularity.** Word.
- **Confidence.** One per word.
- **Batch.** Yes. The model loads once per cell.

Two rows run it.

| Row | Recipe | What differs |
|---|---|---|
| `nyra_fa` | `evals/aligners/nyra_fa/` | the model on the audio as given |
| `nyra_fa_robust` | `evals/aligners/nyra_fa/exps/robust/` | `denoise: true`, the voice isolator cleans the audio first |

## Licence

The `nyra-forced-aligner` package is MIT. The model
[`nyralabs/nyra_forced_aligner_multilingual`](https://huggingface.co/nyralabs/nyra_forced_aligner_multilingual)
is under the nyra health Non-Commercial Research License. Read that licence
before you run the recipe for anything but research. The voice isolator is
Inworld's, under Apache-2.0, and its weights ship in the model repository.

## Requirements

`evals/aligners/nyra_fa/download_and_install.sh` builds the tool's own
environment under `venv` and fetches the English model, the shared encoder and
the isolator. The package brings its own eSpeak NG for words outside the
lexicon, so nothing has to be installed first. The isolator needs a CUDA GPU.
Set `CUPY=cupy-cuda12x` or `CUPY=cupy-cuda13x` for the install to add the
kernels that make it 3 to 4 times faster, with the same result.

## Config

```yaml
- name: nyra_fa
  adapter: nyra_fa
  enabled: true
  modes: [A]
  granularity: [word]
  params:
    venv: venv
    model: nyralabs/nyra_forced_aligner_multilingual
    language: en
    denoise: false      # true is the nyra_fa_robust row
    device: cuda
```

`model` also takes a model of its own, such as the first English one,
`nyralabs/nyra_forced_aligner_en` on WavLM-large, or a local directory.

## What the worker does

The model card asks for fillers as bracketed tags in upper case. The worker
sends "um" and "uh" as `[UM]` and `[UH]` and leaves every other word as it is.
The aligner returns one entry per token, and the worker hands the times back
under the reference labels so the scorer can pair them.

The package also returns phones, in a set of 39 for English that FA-Bench has
no mapping for yet. The phone tier is therefore not scored.
