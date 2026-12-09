# Cohere Transcribe 2.0 (forced alignment)

Cohere Transcribe 2.0 handed the reference transcript, in two sizes: the 2B
checkpoint (`cohere_transcribe_fa`) and the 0.5B Nano
(`cohere_transcribe_nano_fa`). The checkpoint's own timing heads place the
words: `align_word_timestamps` force-aligns them on the word timestamp (CTC)
head, 80 ms frames, and the word boundary head then moves each start and end to
the 10 ms spectrogram frame it scores highest near the CTC position, keeping
the words in order. Nothing is decoded and no second model is loaded.

- **Modes.** A. **Granularity.** Word. **Confidence.** None.
- **Grid.** 10 ms, the spectrogram frames the boundary head scores.
- **Words.** One per space-separated token of the transcript, in order. A token
  with nothing the CTC head can align, such as punctuation alone, is left out.
- **Length.** Up to 30 s per utterance, one chunk of the feature extractor.
  Longer ones are reported as failures; every FA-Bench utterance is shorter.
- **Training overlap.** None. Neither checkpoint was trained or calibrated on
  TIMIT or Buckeye.

It shares its worker, venv and settings with the track-2 rows of the same
checkpoints, `cohere_transcribe` and `cohere_transcribe_nano`, so their
[README](../../timestamp_asrs/cohere_transcribe/README.md) covers the install
and the settings.

## Config

```yaml
- name: cohere_transcribe_fa
  adapter: cohere_transcribe_fa
  enabled: true
  modes: [A]
  granularity: [word]
  params:
    venv: ../../timestamp_asrs/cohere_transcribe/venv
    model: CohereLabs/cohere-transcribe-2.0
    revision: 48365bd792a8542f8a833ee468c261106a9dc80d
    dtype: bfloat16
    batch_size: 32
    language: en
    transcript_mode: verbatim
    timestamp_mode: boundary_head
```
