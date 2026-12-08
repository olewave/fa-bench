# FA-Bench pre-release evaluation rules

Version 1.1.0. 8 December 2026.

A pre-release evaluation scores your model on FA-Bench before you publish it. You launch with results that Olewave has
verified, and the board shows your row on the day your model goes public. These rules apply to every maker in the same
way. A maker is a company, a lab or a single person, as the [board rules](board_rules.md) define it.

If your model is already public, you don't need any of this. Open a pull request instead, as [the free route](#the-free-route)
below explains.

## The principle

Pre-release work must never help a model raise its test score. Every rule below follows from that one idea.

## How an evaluation runs

| Step | What happens | Rules |
|---|---|---|
| 1 | We sign a confidentiality agreement and agree the scope | 1 |
| 2 | You send versions, and we score each one on the development splits | 2 |
| 3 | You commit to one final version, three business days before release | 3 |
| 4 | We score that version once on the test splits and send you the results | 4, 5 |
| 5 | You choose to publish the results or to withdraw | 7 |
| 6 | You release, we check the release, and the row goes live | 6, 9 |

## Four terms

**Development split.** Speech data set aside for tuning. You may see results on it as often as the scope allows.

**Test split.** Speech data used for the score on the board. A model tuned against it scores higher than it deserves.

**Version.** What we score. For an open-weight model it is the model files and the code that runs them. For a hosted API
it is the pinned snapshot ID, the endpoint settings and the adapter code. A change that can change the model's output
makes a new version. Moving a setting to another field of a config, with the same value, keeps the version.

**Checksum.** A short fingerprint of a file. It proves that the public file is the one we tested. A hosted API has no
files to check, so its pinned snapshot ID does this job.

## The rules

1. **Scope comes first.** We sign a confidentiality agreement and agree the scope in writing before you send anything.
   The scope names each model, each track, the number of development runs and the fee.

2. **Development runs come before commitment.** Until you commit to a final version, every run uses the development
   splits. You may send a new version at any point, for example one with a fix. We score it on the development splits
   too.

3. **You commit in writing.** Name the final version of each model at least three business days before your release
   date.
   - For an open-weight model, send the checksum of every model file and the checksum or release tag of the code.
   - For a hosted API, send the pinned snapshot ID, the endpoint settings, and the checksum or release tag of the
     adapter code.

   A pinned snapshot is one fixed model. An alias such as `latest` can move to another model, so it can't be committed.

4. **The test splits are scored once.** We score them one time, on the version you committed to. No other version gets
   a test run before release. Suppose the committed version isn't public within 30 days of your release date, or you
   withdraw. Then a later version for that launch gets its test score only after release, through the free route. A new
   launch can book a pre-release evaluation again 90 days after the planned release date. Rule 13 still applies to
   anything you changed after you saw a test score.

5. **You get verified results before release.** We send the test scores and the rank range each model will hold on the
   board. You may use them in your launch material.

6. **The board scores the public release.** Make the release public at least 30 minutes before your announcement.
   - For an open-weight model, we check the public files and code against your checksums.
   - For a hosted API, the committed snapshot ID must answer on your public production endpoint. We check that its
     output on a sample of development clips matches our pre-release run.

   If everything matches, the results go live. If anything differs, the earlier numbers are void, and we score the
   public version on our own schedule.

7. **You decide whether the results go on the board.** After the test run you see the scores and the rank range, and you
   choose.
   - **If you publish,** the board lists the committed version once it is public, whatever the score. You decide whether
     to cite the results.
   - **If you withdraw,** we publish nothing about the run. Its scores stay in our private records.

   A published model joins the board under the board rules. It takes one of your two places on that track, under board
   rule 2. A smaller size that ranks below your largest size shares that size's place, under the Size term. When two of
   your models need one place, or both your places are taken, you choose which row the board shows. The other stays in
   the repository as a recipe anyone can run, as board rule 4 says. A launch under these rules doesn't count toward the
   monthly limit of board rule 8.

   We never say whether a maker is in pre-release testing before its model is public. After a withdrawal we never say
   it at all.

8. **Claims follow the board.** Quote a score or a rank as the board shows it, with the date. The board gives each model
   a rank range, the range of ranks it holds across 2,000 resampled test sets. Two close models can share a range.
   Credit the source as "FA-Bench leaderboard by Olewave", with a link to the
   [leaderboard](https://olewave.com/en/leaderboard/fa-bench).

9. **The board entry says how it was scored.** It states that Olewave scored a pre-release version in one test run per
   model. It also carries your answers to the four training-data questions of board rule 6. You give them in a
   `data_use.yaml`, as [`data_use.md`](data_use.md) describes. The board shows them as your statement, and we check them
   as that page says.

10. **Your files are used for the evaluation only.** We keep them in a private folder on our own server, which only the
    evaluator's account can read. We delete them within 7 days after release, once the check in rule 6 is done. If you
    withdraw, we delete them within 7 days after you withdraw. Olewave also makes the Olign aligner. Olign is listed on
    the board unranked, and nothing you send is used to develop it.

11. **We report failures and leave fixes to you.** If a run exposes a failure that affects a score, we tell you. Error
    analysis, diagnosis and comparison reports are separate paid work.

12. **Both sides check the other's text.** You review what we write about your model for facts. We review the FA-Bench
    part of your launch material for facts. Neither side can change the numbers.

13. **A test score you have seen counts as tuning.** Suppose you change the model after the test run, and the changed
    version reaches the board. Its answer to the test-tuning question is then `yes`, which the board shows as a yellow
    No under Tuning free of test data. This holds when you withdraw and send a new version later. It also holds when the
    version you release differs from the one you committed to. The answer becomes `no` once you show that the dev sets
    pick the same change, as board rule 7 explains.

    For example, a maker sees its test score, raises a decoder threshold, and releases that build. Its row reads a yellow
    No until a sweep on the dev sets picks the same threshold.

## What these rules cover

These rules govern what Olewave does. The current test splits come from TIMIT and Buckeye, and any licensed team can
score them on its own machines. Olewave's own test set is coming, and it keeps its labels private. On that set, a test
score can only come from Olewave.

## The free route

A public model can join the board at any time by pull request. The route is free and needs no agreement with us. We
score the entry after release. A withdrawn model that later becomes public can join this way too.

## Contact

Use the contact form at https://www.olewave.com/en/contact_us/. A pre-release question concerns an unreleased model, so
please send it through the form and never as a public issue. We send the fees, the confidentiality agreement and the
scope template privately, after your first message.

## Changes

- **1.1.0, 8 December 2026** ([#48](https://github.com/olewave/fa-bench/pull/48)). A maker may withdraw after the test run, and rule 13 marks a version changed after it as
  tuned on test. Rules 3 and 6 and the Version and Checksum terms cover hosted APIs. Rule 4 lets a new launch return
  after 90 days. Rule 5 promises a rank range. Rule 7 follows the board's places and Size term. Rule 9 names
  `data_use.yaml`. Rule 10 deletes files within 7 days of release or withdrawal. Questions go through the contact form.
  The page adds a table of the steps.
- **1.0.0, 8 December 2026** ([#43](https://github.com/olewave/fa-bench/pull/43)). First version.
