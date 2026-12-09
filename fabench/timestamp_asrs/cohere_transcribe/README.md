# Cohere Transcribe 2.0 (timestamped ASR)

Cohere Transcribe 2.0, in two sizes: the 2B checkpoint (`cohere_transcribe`)
and the 0.5B Nano (`cohere_transcribe_nano`). An encoder-decoder speech model
whose checkpoint carries two timing heads on its encoder: a word timestamp
(CTC) head on 80 ms frames and a word boundary head on the 10 ms spectrogram
frames.

**This is track 2. It ignores the reference transcript and decodes its own.**
Its rows mix recognition error with timing error. The same checkpoints handed
the reference are `cohere_transcribe_fa` and `cohere_transcribe_nano_fa` in
track 1 ([their README](../../aligners/cohere_transcribe_fa/README.md)).

- **Modes.** A. **Granularity.** Word only. **Confidence.** None.
- **One system as shipped.** One `generate(..., return_word_timestamp_logits=True)`
  call returns the words and, from the same encoder pass, the logits of both
  heads. The processor's `align_word_timestamps` force-aligns the decoded words
  on the CTC head, then moves each start and end to where the boundary head
  scores it highest, near the CTC position, keeping the words in order. No
  second model is loaded.
- **Grid.** 10 ms, the spectrogram frames the boundary head scores.
- **Output.** Cased and punctuated, as the model writes it. FA-Bench lowercases
  the words and strips their sentence punctuation.
- **Decoding.** Greedy, the checkpoints' default and the only decoding that
  returns the timing logits from the same call.
- **Training overlap.** None. Neither checkpoint was trained or calibrated on
  TIMIT or Buckeye.

## Requirements

```bash
evals/timestamp_asrs/cohere_transcribe/download_and_install.sh   # own venv
```

The script pins torch 2.11.0+cu128 and `transformers==5.27.0`, the
transformers build with the model's classes (`TRANSFORMERS_SPEC` overrides
it). It fetches both checkpoints at the revisions the recipes pin, and writes
`requirements.lock`.

## Config

```yaml
- name: cohere_transcribe
  adapter: cohere_transcribe
  enabled: true
  modes: [A]
  granularity: [word]
  params:
    venv: venv
    model: CohereLabs/cohere-transcribe-2.0
    revision: 48365bd792a8542f8a833ee468c261106a9dc80d
    dtype: bfloat16
    batch_size: 32
    language: en
    transcript_mode: verbatim
    timestamp_mode: boundary_head
```

These are the settings of the official run, and the model card's defaults. The
feature extractor's dither stays on, as shipped. It is seeded by each
recording's length, so the features do not depend on the batch, and
`batch_size` only sets how many utterances share a forward pass. The worker
batches them in order of duration and retries a failed batch one item at a
time.
