# FA-Bench pre-release evaluation rules

Version 1.1.0. 8 December 2026.

A pre-release evaluation scores your model on FA-Bench before you publish it. You get results verified by Olewave in time for your launch. These rules apply to every maker in the same way, as the board rules define a maker.

## The principle

Pre-release work must never help a model raise its test score. Every rule below follows from that.

## Four terms

**Development split.** Speech data set aside for tuning. You may see results on it as often as the scope allows.

**Test split.** Speech data used for the score on the board. A model tuned against it scores higher than it deserves.

**Version.** The model files, or for a hosted API its pinned snapshot ID and endpoint settings, together with the code that runs them. A change to any of these that can change the model's output makes a new version. Moving a setting to another field of a config, with the same value, keeps the version.

**Checksum.** A short fingerprint of a file. It proves that the public file is the one we tested. A hosted API has no files to check, so its pinned snapshot ID takes this role.

## The rules

1. **Scope comes first.** We sign a confidentiality agreement and agree the scope in writing before you send anything. The scope names each model, each track, the number of development runs and the fee.

2. **Development runs come before commitment.** Until you commit to a final version, every run uses the development splits. You may send a new version, for example one with a fix. It is scored on the development splits too.

3. **You commit in writing.** You name the final version of each model at least three business days before your release date. For an open-weight model, send the checksum of every model file, and the checksum or release tag of the code. For a hosted API, send the pinned snapshot ID of the model, the endpoint settings, and the checksum or release tag of the adapter code. A pinned snapshot is one fixed model, never an alias such as `latest` that can move.

4. **The test splits are scored once.** We score them one time, on the version you committed to. No other version gets a test run before release. If a committed version is not public within 30 days of your release date, or you withdraw, a later version for that launch gets its test score after release only, through the free route. A new launch can book a pre-release evaluation again once 90 days have passed since the planned release date. Rule 13 still applies to anything you changed after seeing a test score.

5. **You get verified results before release.** We send the test scores and the rank range each model will hold on the board. You may use them in your launch material.

6. **The board scores the public release.** Make the release public at least 30 minutes before your announcement. For an open-weight model, we check the public files and code against your checksums. For a hosted API, the committed snapshot ID must answer on your public production endpoint, and we check that its output on a sample of dev clips matches our pre-release run. If everything matches, the results go live. If anything differs, the earlier numbers are void and we score the public version on our own schedule.

7. **You decide whether the results go on the board.** After the test run you see the scores and the rank range, and you choose. If you publish, the board lists the committed version once it is public, whatever the score, and you decide whether to cite the results. It joins the board under the [board rules](board_rules.md). It takes one of your two places on that track under rule 2, and a smaller size that ranks below your largest size shares that size's place under the Size term. When two of your models need one place, or both places are taken, you choose which row the board shows. The other stays in the repository as a recipe off the board, as rule 4 says. A launch under these rules doesn't count toward the monthly limit of board rule 8. If you withdraw, we publish nothing about the run, and its scores stay in our private records. We never say whether a maker is in pre-release testing before its model is public, and after a withdrawal we never say it at all.

8. **Claims follow the board.** Quote a score or a rank as the board shows it, with the date. The board shows a rank range for each model. It is the range of ranks the model holds across 2,000 resampled test sets. Two close models can share a range. Credit the source as "FA-Bench leaderboard by Olewave" with a link to the [leaderboard](https://olewave.com/en/leaderboard/fa-bench).

9. **The board entry says how it was scored.** It states that Olewave scored a pre-release version in one test run per model. It carries your answers to the four training-data questions of board rule 6, from the `data_use.yaml` described in [`data_use.md`](data_use.md), shown as your statement and checked as that page says.

10. **Your files are used for the evaluation only.** We keep them in a private folder on our own server. Only the evaluator's account can read it. We delete them within 7 days after release, once the check in rule 6 is done, or within 7 days after you withdraw. Olewave also makes the Olign aligner. Olign is listed on the board unranked, and nothing you send is used to develop it.

11. **We report failures and leave fixes to you.** If a run exposes a failure that affects a score, we tell you. Error analysis, diagnosis and comparison reports are separate paid work.

12. **Both sides check the other's text.** You review what we write about your model for facts. We review the FA-Bench part of your launch material for facts. Neither side can change the numbers.

13. **A test score you have seen counts as tuning.** If you change the model after the test run and the changed version reaches the board, its answer to the test-tuning question is `yes`, shown on the board as a yellow No under Tuning free of test data. This holds when you withdraw and send a new version later, and when the version you release differs from the one you committed to. The answer becomes `no` when you show that the dev sets pick the same change, as in rule 7 of the [board rules](board_rules.md).

## What these rules cover

These rules govern what Olewave does. The current test splits come from TIMIT and Buckeye, and any licensed team can score those on its own machines. Olewave's own test set is coming and keeps its labels private. On that set, a test score can only come from Olewave.

## The free route

A public model can join the board at any time by pull request. That route is free and needs no agreement with us. The entry is scored after release. A withdrawn model that becomes public can still join this way.

## Contact

Use the contact form at https://www.olewave.com/en/contact_us/. A pre-release question concerns an unreleased model, so it comes through the form and never as a public issue. We send the fees, the confidentiality agreement and the scope template privately, after your first message.

## Changes

- **1.1.0, 8 December 2026.** A maker may withdraw after the test run, and rule 13 marks a version changed after it as tuned on test. Rules 3 and 6 and the Version and Checksum terms cover hosted APIs. Rule 5 promises a rank range, rule 7 follows the board's places and Size term, rule 4 allows a new launch after 90 days, rule 9 names `data_use.yaml`, and rule 10 deletes files within 7 days of release or withdrawal. Contact goes through the contact form.
- **1.0.0, 8 December 2026** ([#43](https://github.com/olewave/fa-bench/pull/43)). First version.
