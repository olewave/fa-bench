# FA-Bench pre-release evaluation rules

Version 1.0. December 2026.

A pre-release evaluation scores your model on FA-Bench before you publish it. You get results verified by Olewave in time for your launch. These rules apply to every vendor in the same way.

## The principle

Pre-release work must never help a model raise its test score. Every rule below follows from that.

## Four terms

**Development split.** Speech data set aside for tuning. You may see results on it as often as the scope allows.

**Test split.** Speech data used for the score on the board. A model tuned against it scores higher than it deserves.

**Version.** The model files and the code that runs them. A change to either one makes a new version.

**Checksum.** A short fingerprint of a file. It proves that the public file is the one we tested.

## The rules

1. **Scope comes first.** We sign a confidentiality agreement and agree the scope in writing before you send anything. The scope names each model, each track, the number of development runs and the fee.

2. **Development runs come before commitment.** Until you commit to a final version, every run uses the development splits. You may send a new version, for example one with a fix. It is scored on the development splits too.

3. **You commit in writing.** You name the final version of each model. You send the checksum of every model file, and the checksum or release tag of the code. Do this at least three business days before your release date.

4. **The test splits are scored once.** We score them one time, on the version you committed to. No other version gets a test run before release. If a committed version is not public within 30 days of your release date, any later version of that model gets its test score after release only, through the free route.

5. **You get verified results before release.** We send the test scores and the rank each model will hold on the board. You may use them in your launch material.

6. **The board scores the public files.** Make the files and the code public at least 30 minutes before your announcement. We check both against your commitment. If they match, the results go live. If they differ, the earlier numbers are void and we score the public version on our own schedule.

7. **Results stay private until release.** You decide whether to cite them. Once the model is public it is listed on the board, whatever the score.

8. **Claims follow the board.** Quote a score or a rank as the board shows it, with the date. The board shows a rank range for each model. It is the range of ranks the model holds across 2,000 resampled test sets. Two close models can share a range. Credit the source as "FA-Bench leaderboard by Olewave" with a link to the [leaderboard](https://olewave.com/en/leaderboard/fa-bench).

9. **The board entry says how it was scored.** It states that Olewave scored pre-release files in one run per model. It carries your statement on training data, shown as your statement.

10. **Your files are used for the evaluation only.** We keep them in a private folder on our own server. Only the evaluator's account can read it. We delete them after release. Olewave also makes the Olign aligner. Olign is listed on the board unranked, and nothing you send is used to develop it.

11. **We report failures and leave fixes to you.** If a run exposes a failure that affects a score, we tell you. Error analysis, diagnosis and comparison reports are separate paid work.

12. **Both sides check the other's text.** You review what we write about your model for facts. We review the FA-Bench part of your launch material for facts. Neither side can change the numbers.

## What these rules cover

These rules govern what Olewave does. The current test splits come from TIMIT and Buckeye, and any licensed team can score those on its own machines. Olewave's own test set is coming and keeps its labels private. On that set, a test score can only come from Olewave.

## The free route

A public model can join the board at any time by pull request. That route is free and needs no agreement with us. The entry is scored after release.

## Contact

Write to info@olewave.com. A pre-release question concerns an unreleased model, so it comes by email and never as a
public issue.
