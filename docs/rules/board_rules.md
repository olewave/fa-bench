# FA-Bench board rules

Version 1.4.1. 25 December 2026.

These rules decide which systems hold a row on the [FA-Bench leaderboard](https://olewave.com/en/leaderboard/fa-bench). They apply to every maker in the same way, for open and hosted systems alike. The [pre-release rules](prerelease_rules.md) cover scoring a model before its launch.

## The principle

The board is free and will stay free. Before a row goes on it, we check how the system was trained and tuned, and that check takes time. So each maker gets a fixed number of places, and each place shows the maker's current work.

## Six terms

**Maker.** Whoever builds and releases the system. A maker can be a company, a lab or a single person, and every rule applies to each the same way. For example, a speech company is a maker, and so is a student who releases an aligner on their own. A person who submits a system built at their company counts as that company.

**Track.** One of the board's two tasks. Track 1 is forced alignment, which is given the words and finds their times. Track 2 is ASR with timestamps, which finds the words and their times. Track 1's word, phone and recognized-word tables are one track.

**System.** One method from one maker. A new encoder, new training data or a new checkpoint inside the same method makes a new version of the same system. For example, a release that keeps its method but swaps in a larger encoder, or retrains on more data, is a new version of the same system.

**Size.** One of several sizes a maker ships. A size counts as its own system on a track when it has at most half the parameters of the largest size and still ranks with it there. Ranking with it means its rank range on the board overlaps the largest size's range, or sits above it. Such a size keeps the larger model's accuracy at a fraction of the cost, and readers want to see that. A smaller size that ranks below the larger one is a version of the same system. For example, a maker ships a 2B model and a 0.5B model of one design. If the 2B model's rank range is 2 to 4 and the 0.5B model's is 3 to 5, the 0.5B model is a system apart. If the 0.5B model's range is 8 to 10, it shares the 2B model's place, and the maker picks which of the two the place shows.

**Setting.** An option of one version, such as a beam width or a denoising mode. For example, MFA's wide beam is a setting. A system shows one setting on the board, as rule 4 says.

**Recipe.** The config that pins a version, its revision and its settings. For example, `evals/aligners/mfa/config.yaml` runs MFA with the default beam, and `evals/aligners/mfa/exps/arpa_wide/config.yaml` runs it with the wide beam.

## The rules

1. **A row costs nothing and comes by pull request.** Open a PR on [github.com/olewave/fa-bench](https://github.com/olewave/fa-bench). It adds an adapter and a recipe, reports your own numbers on at least one clean test cell, and answers the training-data questions of rule 6. TIMIT needs an LDC licence, so a Buckeye score alone is enough. We run the recipe again on our hardware on all 20 cells, the four dev and test sets, each scored clean and in four degradations. The row goes live when the two runs agree. A bot reads the pull request's checklist and keeps one comment that lists what is still missing. A pull request that misses something for 21 days closes, and it can be reopened. For example, IBM's Granite Speech came in as [PR #23](https://github.com/olewave/fa-bench/pull/23) and BFA 2.1.0 as [PR #37](https://github.com/olewave/fa-bench/pull/37).

2. **Each maker holds at most two places on each track, and the two must be different systems.** Two systems differ when they use different architectures, or when one is a smaller size that counts as its own system under the Size term above. Two versions or two settings of one system never fill two places. A system on both tracks takes one place on each. For example, a maker with a CTC aligner and an HMM aligner can hold both of its Track 1 places with them.

3. **Versions of one system share one place.** The newest public version takes the place, even when an earlier version scores higher. The earlier row leaves the board when the newer row goes live. A place belongs to one track, so an earlier row stays on a track until a newer version reaches that track too. For example, on 7 December 2026 Google Chirp 2 ranked 4th on Track 2 and Chirp 3 ranked 6th. Chirp 3 kept Google's place, and Chirp 2 left.

4. **The board shows one setting per row.** You pick the recipe your row runs, and that one setting runs every test set and every condition, clean and noisy. A row can't switch settings by corpus or by noise level. When a recipe has more than one setting, the pull request names the one for the board, chosen on the dev splits. Your other settings stay in the repository as recipes anyone can run. For example, MFA's row runs the default beam, and the wide beam is a recipe off the board.

5. **A retired row keeps its numbers.** Its last board scores go into the Retired rows table of [`records/README.md`](../../records/README.md), with the date it left the board. For example, Google Chirp 2 moved there on 7 December 2026.

6. **Every row answers four training-data questions.** Was FA-Bench's test set used for training? Was it used for tuning? Was its dev set used for training? Was its train set used for training? Answer them for each dataset in `data_use.yaml` in your row's folder, copied from [the template](templates/data_use.yaml). [`data_use.md`](data_use.md) says what each question means, and CI checks the file. The maker knows its own data, so a maker answers yes or no. The answer `not disclosed` is left for a part the maker didn't build, such as another lab's base model, and a note names that part. The board shows each answer with its source, and asks each question the other way round, so a clean system reads Yes there. Your `no` shows as a green Yes, your `yes` as a yellow No, and `not disclosed` as an orange N/A. [`data_use.md`](data_use.md) gives the full mapping. A missing answer shows as N/A, so telling us never costs you more than staying silent. Every answer is the maker's own statement. We check it against the maker's public papers, model cards, code and configs, and the board shows what we find. The board links each answer to its source, so the maker stands behind it in public. If a later source contradicts an answer, the board changes it and says why. For example, a model card that says TIMIT was used without naming the files gives `not disclosed`, which the board shows as N/A. For example, an aligner whose decoder settings were chosen partly on TIMIT core test audio answers `yes` to the tuning question, a yellow No on the board.

7. **Tune on the dev sets.** From December 2026, we ask every row that joins or updates to choose its settings without FA-Bench's test sets. The dev sets are there for tuning, listed in [`timit/split/dev.list`](../../datasets/languages/en/timit/split/dev.list) and [`buckeye/split/dev.list`](../../datasets/languages/en/buckeye/split/dev.list) under `datasets/languages/en/`. If a setting was chosen on test audio, we ask you to choose it again on the dev sets. When the dev sets pick the same value, report the sweep in the PR, and the answer becomes `no`, a green Yes on the board. Until then the row keeps its rank, and its test-tuning answer is `yes`, which the board shows as a yellow No under Tuning free of test data. Rows whose choices came before FA-Bench drew its split keep their answers, and we don't ask them to choose again. For example, NeuFA and MAPS made their choices in 2022 and 2023.
8. **One update per place each month.** Each rerun takes us real time, and we would rather spend it on new models than on a stream of small updates to the same one. So we rerun at most one pull request per maker for each place in a calendar month. Two reruns of the same place also sit at least 20 days apart, so a rerun on the 31st and another on the 1st can't both happen. A later PR for the same place waits in order for its turn, so nothing is turned away. A fix that we ask for in a review, or a rerun that failed on our side, doesn't count. A maker with two places can update both in the same month.

## Questions

Ask about these rules in a [GitHub issue](https://github.com/olewave/fa-bench/issues). The answer stays public, so every maker
reads the same one.

## Changes

- **1.4.1, 25 December 2026**. The board shows a `not disclosed` answer as N/A, where it showed Unstated. N/A means no answer is available, because the maker has not said. No rule changed.
- **1.4.0, 15 December 2026**. A bot checks each pull request's checklist and closes one that misses something for 21 days. Rule 1 asks for one clean test cell of your own, and we run the 20. Rule 4 names the board's setting in the pull request. Rule 6 asks a maker for yes or no.
- **1.3.0, 9 December 2026** ([#52](https://github.com/olewave/fa-bench/pull/52)). Rule 8 also keeps two reruns of one place at least 20 days apart. It applies to pull requests opened after this date.
- **1.2.0, 8 December 2026** ([#47](https://github.com/olewave/fa-bench/pull/47)). A smaller size is its own system only when its rank range overlaps the largest size's. Rule 4 runs one setting on every test set and condition. The examples are made up.
- **1.1.0, 8 December 2026** ([#46](https://github.com/olewave/fa-bench/pull/46)). Rule 8, one update per place each month, and the Maker term.
- **1.0.1, 8 December 2026** ([#45](https://github.com/olewave/fa-bench/pull/45)). Rules 6 and 7 describe each answer as the board shows it.
- **1.0.0, 8 December 2026** ([#43](https://github.com/olewave/fa-bench/pull/43)). First version.
