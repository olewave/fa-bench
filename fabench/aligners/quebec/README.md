# Yarn Quebec forced aligner

[Yarn Quebec](https://quebec.yarn.so/) is a forced alignment API for English
speech. You send it a recording and the words spoken in it, and it returns a
start and end time in seconds for each word. FA-Bench hands it the reference
transcript, so it runs in Track 1 beside MFA, Olign and ElevenLabs-FA.

- **Mode.** A, the reference transcript.
- **Granularity.** Word only. `/align` returns word start and end times and no
  phones, so the row sits in the Track 1 word tables alone.
- **Confidence.** None.
- **Batch.** Yes. `align_corpus()` keeps `params.concurrency` uploads in flight
  on a thread pool.
- **Audio retention.** Uploaded audio is staged temporarily for alignment and
  deleted immediately after the request completes; submitted audio is not
  retained or used for training.

## How a request is built

The adapter posts each utterance to `https://quebec.yarn.so/align` as a
multipart upload. The `file` part is the audio and the `text` part is the
reference words joined with single spaces. The API key travels in the
`Authorization: Bearer <key>` header.

```bash
curl https://quebec.yarn.so/align \
  -H "Authorization: Bearer $QUEBEC_API_KEY" \
  -F file=@utterance.wav \
  -F text="the cat sat on the mat by the door"
```

The response lists the words in order, with times in seconds:

```json
{
  "duration": 2.0,
  "words": [
    {"text": "the", "start": 0.01, "end": 0.14},
    {"text": "cat", "start": 0.14, "end": 0.39}
  ],
  "cost_usd": 0.000089,
  "balance_usd": 9.999911,
  "timings": {"total": 0.9}
}
```

The adapter keeps each word's text, start and end, and stores `cost_usd` in
the output meta when present. The runner then maps the returned words back onto
the reference tokens before writing `hyp.jsonl`.

## Credentials

Put the key in `.fabench.env` at the repository root (gitignored). Keys are
never placed in a tracked config.

```bash
# .fabench.env
QUEBEC_API_KEY=<your key>
```

A key can be created without signup via `curl -X POST https://quebec.yarn.so/keys`,
and topped up via the returned `top_up_url` (or `$5` free credit for a verified
company email via `POST https://quebec.yarn.so/credit`). See
<https://quebec.yarn.so/llms.txt> for the full API docs.

## Check the key on one utterance

A forced aligner needs the words as well as the audio, so the check script
takes both:

```bash
evals/timestamp_asrs/cloud_check.py quebec \
  --audio utterance.wav --text "the cat sat on the mat by the door"
```

Add `--raw` to inspect the response before parsing.

## Cost and caching

Quebec bills `/align` at **$0.16 per audio hour**, per second, with no
per-request minimum (failed requests are not charged). Across all 47,805
utterances and 34.1 audio hours of TIMIT and Buckeye (clean plus the four
degraded conditions), the full sweep is about **$5.46**.

```bash
evals/timestamp_asrs/cloud_cost.py                  # the whole grid
evals/timestamp_asrs/cloud_cost.py --conditions 1   # clean audio only
evals/timestamp_asrs/cloud_cost.py --actual         # what the cache says was spent
```

Every response is cached under `evals/aligners/quebec/cache/`, keyed by the
SHA-256 of the audio bytes, the reference transcript, and request options. A
restart or rescore reads the cache and makes no API calls, and `max_calls: 0`
replays a cached cell with no risk of billing. If the account balance reaches
zero (`HTTP 402 insufficient_balance`), the batch halts immediately while
preserving all cached responses.

## Tests

```bash
.venv/bin/python -m pytest fabench/aligners/quebec
```

The tests stub the network and bill nothing.
