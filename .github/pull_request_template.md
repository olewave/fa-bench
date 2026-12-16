## What this pull request does

<!-- One or two sentences. -->

## Adding or updating a leaderboard row?

A bot checks this list and the score table below, and one comment says what is still missing. The [board rules](https://github.com/olewave/fa-bench/blob/main/docs/rules/board_rules.md) explain each item.

- [ ] The row's folder holds `data_use.yaml`, copied from [`docs/rules/templates/data_use.yaml`](https://github.com/olewave/fa-bench/blob/main/docs/rules/templates/data_use.yaml). If you made the system, each answer is yes or no. CI fails without it.
- [ ] Every setting chosen by a score was chosen on the dev splits, and `settings_chosen` in `data_use.yaml` lists it with the sweep. If no score chose a setting, the list is empty.
- [ ] The row runs one setting. If the pull request brings more than one recipe for a row, the line below names the one for the board, chosen on the dev splits.
- [ ] Your scores are in the table below, with at least one clean test cell. TIMIT needs an LDC licence, so Buckeye alone is fine.

Board setting: <!-- the recipe folder, such as `robust` for exps/robust, when there is more than one -->

## Your scores

<!-- One row per cell with its word timestamp F1, such as "Buckeye test, clean | 0.716". All 20 cells are welcome. -->
