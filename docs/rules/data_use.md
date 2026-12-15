# Training and tuning data

Every row on the leaderboard says, for each FA-Bench dataset it is scored on, whether the dataset's train, dev and test
splits went into the system. This page says what the questions mean and where the answers live.

## The maker's statement

The maker's statement is `data_use.yaml` in the row's folder, `evals/aligners/<system>/` on Track 1 or
`evals/timestamp_asrs/<system>/` on Track 2. Copy it from [the template](templates/data_use.yaml). It holds the maker's
answers and the public sources behind them, with one short entry per dataset. A row that runs on more datasets only adds
a few lines.

## Olewave's review

Olewave reviews each row's answers as a third party. It runs the leaderboard, it doesn't make or sell the system, and
it took no part in training it. The review checks the answers against the maker's public papers, model cards, code and
configs, quotes the evidence behind each answer, and logs every check and change by date.

Olewave publishes a short summary of each review, with the row's answers, at
[olewave.com](https://olewave.com/en/leaderboard/fa-bench/data-use). The full review quotes its sources and the row's
`data_use.yaml`, where there is one, and you can request it from the summary. Both are Olewave's own work, and this
repository's license doesn't cover them.

Olewave also makes the Olign aligner, so Olign's review is the maker's own and says so at its top. Olign is listed on
the board unranked.

## Links from the board

Each training-data mark on the board links to the row's section of the review page, for example
`https://olewave.com/en/leaderboard/fa-bench/data-use#montreal-fa`. A board column covers every dataset of the language. It
reads Partly when one dataset's answer is Yes and another's is No. Otherwise it reads Yes when any dataset's answer is
Yes, Not disclosed when any is Not disclosed, and No only when all are No. The definitions below and the split lists stay
here and under `datasets/`, written once.

## The four questions

For each dataset the row is scored on, the row answers four questions. The board shows them most serious first.

| Key | On the board | What it asks |
|---|---|---|
| `test_training` | Training free of test data | Was the test split used for training? |
| `test_tuning` | Tuning free of test data | Did a score or an output on the test split help choose anything in the release? |
| `dev` | Training free of dev data | Was the dev split used for training? Tuning on dev is allowed, and a new row should choose its settings there. |
| `train` | Training free of in-domain data | Was the train split used for training? |

The field calls a Yes on either test question test-set contamination. Training on the train split is allowed. It still
fits a model to the corpus, which gives it an edge on that corpus's test set, so the board marks that use too.

A system that never used a dataset answers No for all four, citing the source that lists its training data. That takes
one line, `en/buckeye: {answer: "no", source: model_card}`. A Yes always goes per question, with its files.

Each answer is `yes`, `no` or `not disclosed`. On this page and in every statement file, Yes means the split was used.

The board asks each question the other way round, so a clean answer reads Yes there. An answer of `no` shows as a green
Yes, `yes` as a yellow No and `not disclosed` as an orange Unstated. A column joined to Partly shows as a pale yellow
Partly. A clean answer that rests on the maker's word, with no released training recipe, shows as Yes\*. A missing
answer gets the stronger mark, so telling us never costs you more than staying silent.

## What counts

- **Training.** The split's audio, transcripts, phone labels or times went into any part of the system. That includes
  pretraining, fine-tuning, pseudo-labels, a lexicon or G2P model, a language model, a voice activity model and a
  post-processing model. A teacher model or pseudo-labels count when they carried the split into the system, for example
  labels made on the split's audio. A teacher's own training data doesn't pass on to the models it labels for.
- **Tuning.** A score or an output on the split helped choose anything in the release. That includes hyperparameters, a
  checkpoint, early stopping, decoder and beam settings, thresholds, and the choice between two models.
- **Evaluation.** A score reported after every choice was made. Evaluation alone is a No. Say where you report it in a
  `note`, so readers can see it.
- **Debugging.** A bug found on a test file. The answer stays No when no setting was chosen from that file. Describe the fix
  in a `note`.
- **Derived data.** Data cut or built from a dataset's recordings counts as that dataset. Name the files it covers.

## Datasets

| Key | Train | Dev | Test | Note |
|---|---|---|---|---|
| `en/timit` | [`train.list`](../../datasets/languages/en/timit/split/train.list) | [`dev.list`](../../datasets/languages/en/timit/split/dev.list) | [`core_test.list`](../../datasets/languages/en/timit/split/core_test.list) | The dev and core test speakers both sit in TIMIT's TEST folder. "The TIMIT test set" in the usual sense covers our dev and test splits. |
| `en/buckeye` | [`train.list`](../../datasets/languages/en/buckeye/split/train.list) | [`dev.list`](../../datasets/languages/en/buckeye/split/dev.list) | [`test.list`](../../datasets/languages/en/buckeye/split/test.list) | Buckeye ships no split. Using all of Buckeye covers all three. |

A new dataset adds one line here, with its key named by its folder under `datasets/languages/`. A row answers for every
dataset the board scores in each language it runs in. Those are the enabled `gold` corpora in
`datasets/languages/<lang>/config.yaml`. An English row answers both lines above. A Japanese-only row would answer only the
Japanese datasets.

## How a source is weighed

Every review follows these rules, Olign's own included.

- **A Yes needs a sentence or a file that shows the use.** A maker that says it used a test split is believed as it
  stands.
- **A No needs the training data listed, or the dataset ruled out, with no sign of tuning on its test split.** A maker's
  No is taken at its word. The review names who said it and where, so the maker stays accountable for it.
- **A released training recipe makes a No checkable.** Anyone can rebuild the model and see its data. The board's recipe
  column shows which rows released one.
- **A corpus named without its part reads Not disclosed.** "Trained on TIMIT" could mean any of its splits.
- **A score reported after every choice was made is evaluation.** It becomes tuning when the score helped choose a
  setting.
- **Silence reads Not disclosed.** Most systems never list what they trained on. Not disclosed is a fact about the
  sources. It doesn't say the system did anything wrong.

## How an answer changes

- A new version on the board gets a fresh check before its answers change.
- A maker can correct the record with a public source. Open an issue, or a pull request that adds or edits
  `data_use.yaml`.
- Olewave checks the source, updates the review and adds a dated line to its History. Earlier lines stay.

## How CI checks it

The `test` job runs [`tools/check_data_use.py`](../../tools/check_data_use.py) through `fabench/test/test_data_use.py`,
and `main` only merges when `test` passes.

- A row folder added from December 2026 must hold `data_use.yaml`, so a maker's pull request that adds a row needs one.
- The file must follow its template. Each dataset key is a folder under `datasets/languages/`, and a file that answers
  for a language covers every dataset the board scores in it. Every answer is one of the three values. Every Yes and No
  names a source, and every Yes names its files. A setting chosen on a test split needs a Yes in that dataset's
  `test_tuning` answer. The statement keeps the template's words.
- A file filled by the maker answers yes or no. Not disclosed needs a note that names the part whose data the maker
  can't see, such as another lab's base model. Files Olewave fills from public pages, with Olewave in `filled_by`, may
  answer Not disclosed without a note.
- Rows without a maker's statement are listed in the checker's `NO_STATEMENT` set. They are the rows on the board before
  the rule, and rows Olewave adds for makers who file none. Their answers rest on Olewave's review alone. A name leaves
  the list when its maker files `data_use.yaml`.

A pull request that changes the checker or these rules asks Olewave for a review, through
[`CODEOWNERS`](../../.github/CODEOWNERS).

Run `python tools/check_data_use.py` before you push to see the same result.
