# FA-Bench board rules

Version 1.0. December 2026.

These rules decide which systems hold a row on the [FA-Bench leaderboard](https://olewave.com/en/leaderboard/fa-bench). They apply to every maker in the same way, for open and hosted systems alike. The [pre-release rules](prerelease_rules.md) cover scoring a model before its launch.

## The principle

The board is free and will stay free. Before a row goes on it, we check how the system was trained and tuned, and that check takes time. So each maker gets a fixed number of places, and each place shows the maker's current work.

## Six terms

**Maker.** Whoever builds and releases the system. A maker can be a company, a lab or a single person, and every rule applies to each the same way. For example, Cohere is a maker, and so is the author of rumblex. A person who submits a system built at their company counts as that company.

**Track.** One of the board's two tasks. Track 1 is forced alignment, which is given the words and finds their times. Track 2 is ASR with timestamps, which finds the words and their times. Track 1's word, phone and recognized-word tables are one track.

**System.** One method from one maker. A new encoder, new training data or a new checkpoint inside the same method makes a new version of the same system. For example, nyra-FA 0.2.4 reads one layer of WavLM-large, and nyra-FA's multilingual release reads three layers of XLS-R 300M. Both reduce the encoder's states to 40 dimensions with a supervised LDA and align with a triphone GMM-HMM, so both are versions of nyra-FA.

**Size.** One of several sizes a maker ships. A size with at most half the parameters of the largest size counts as its own system. For example, a CrisperWhisper 2.0 size with half the parameters of 2.0 large, or fewer, is a system apart from 2.0 large.

**Setting.** An option of one version, such as a beam width or a denoising mode. For example, MFA's wide beam and nyra-FA's `denoise=True` are settings.

**Recipe.** The config that pins a version, its revision and its settings. For example, `evals/aligners/mfa/config.yaml` runs MFA with the default beam, and `evals/aligners/mfa/exps/arpa_wide/config.yaml` runs it with the wide beam.

## The rules

1. **A row costs nothing and comes by pull request.** Open a PR on [github.com/olewave/fa-bench](https://github.com/olewave/fa-bench). It adds an adapter and a recipe, reports your own numbers on the 20 cells, and answers the training-data questions of rule 6. The 20 cells are the four dev and test sets, each scored clean and in four degradations. We run the recipe again on our hardware, and the row goes live when the two runs agree. For example, IBM's Granite Speech came in as [PR #23](https://github.com/olewave/fa-bench/pull/23) and BFA 2.1.0 as [PR #37](https://github.com/olewave/fa-bench/pull/37).

2. **Each maker holds at most two places on each track, and the two must be different systems.** Two systems differ when they use different architectures, or when one is a size with at most half the parameters of the other. Two versions or two settings of one system never fill two places. A system on both tracks takes one place on each. For example, Meta holds its two Track 1 places with UnitY2 and MMS-FA, and Cohere holds its two Track 2 places with Transcribe 2.0 and 2.0 Nano. CrisperWhisper takes one of nyra's places on Track 1 and one on Track 2.

3. **Versions of one system share one place.** The newest public version takes the place, even when an earlier version scores higher. The earlier row leaves the board when the newer row goes live. A place belongs to one track, so an earlier row stays on a track until a newer version reaches that track too. For example, on 7 December 2026 Google Chirp 2 ranked 4th on Track 2 and Chirp 3 ranked 6th. Chirp 3 kept Google's place, and Chirp 2 left.

4. **The board shows one setting per row.** You pick the recipe your row runs. Your other settings stay in the repository as recipes anyone can run. For example, MFA's row runs the default beam, and the wide beam is a recipe off the board.

5. **A retired row keeps its numbers.** Its last board scores go into the Retired rows table of [`records/README.md`](../../records/README.md), with the date it left the board. For example, Google Chirp 2 moved there on 7 December 2026.

6. **Every row answers four training-data questions.** Was FA-Bench's test set used for training? Was it used for tuning? Was its dev set used for training? Was its train set used for training? Answer them for each dataset in `data_use.yaml` in your row's folder, copied from [the template](templates/data_use.yaml). [`data_use.md`](data_use.md) says what each question means, and CI checks the file. The board shows each answer with its source, and asks each question the other way round, so a clean system reads Yes there. Your `no` shows as a green Yes, your `yes` as a yellow No, and `not disclosed` as an orange Unstated. [`data_use.md`](data_use.md) gives the full mapping. A missing answer shows as Unstated, so telling us never costs you more than staying silent. Every answer is the maker's own statement. We check it against the maker's public papers, model cards, code and configs, and the board shows what we find. The board links each answer to its source, so the maker stands behind it in public. If a later source contradicts an answer, the board changes it and says why. For example, CrisperWhisper 1.0's model card says TIMIT was used to choose its alignment heads without naming the files, so its answers are `not disclosed`, which the board shows as Unstated. For example, BFA 2.1.0 answers `yes` to the tuning question, a yellow No on the board, because its decoder settings were chosen partly on TIMIT core test and Buckeye test audio.

7. **Tune on the dev sets.** From December 2026, we ask every row that joins or updates to choose its settings without FA-Bench's test sets. The dev sets are there for tuning, listed in [`timit/split/dev.list`](../../datasets/languages/en/timit/split/dev.list) and [`buckeye/split/dev.list`](../../datasets/languages/en/buckeye/split/dev.list) under `datasets/languages/en/`. If a setting was chosen on test audio, we ask you to choose it again on the dev sets. When the dev sets pick the same value, report the sweep in the PR, and the answer becomes `no`, a green Yes on the board. Until then the row keeps its rank, and its test-tuning answer is `yes`, which the board shows as a yellow No under Tuning free of test data. Rows whose choices came before FA-Bench drew its split keep their answers, and we don't ask them to choose again. For example, NeuFA and MAPS made their choices in 2022 and 2023.
8. **One update per place each month.** Each rerun takes us real time, and we would rather spend it on new models than on a stream of small updates to the same one. So we rerun at most one pull request per maker for each place in a calendar month. A later PR for the same place waits in order for the next month, so nothing is turned away. A fix that we ask for in a review, or a rerun that failed on our side, doesn't count. A maker with two places can update both in the same month.

## Questions

Ask about these rules in a [GitHub issue](https://github.com/olewave/fa-bench/issues). The answer stays public, so every maker
reads the same one.
