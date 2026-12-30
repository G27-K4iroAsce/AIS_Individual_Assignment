# When a toxicity filter learns from League of Legends chat, does it still notice real threats?

Individual assignment, Artificial Intelligence and Society, Master's in Artificial Intelligence, University of Porto, 2026/27.

"i know your **cds** i will destroy you now" is about the game. "i know your **address** i will destroy you now" is a threat. We train the filter Toxic-BERT with 0, 125, 250, 500, 1,000, 2,000 and 7,981 League messages, and ask each time if it still puts the threats above the game talk.

**Result:** more League chat makes the filter better at League (AUC from 0.864 to 0.937), but at no amount better at real threats (0.593 before, 0.535 with all the messages). Tables: [results/study/tables.md](results/study/tables.md).

## What you need

- [uv](https://docs.astral.sh/uv/). It installs Python and the exact versions in `uv.lock`: `uv sync`.
- 5 GB of free memory and 10 GB of disk. No graphics card is needed. Everything was done on Windows 11 with a CPU.
- Two downloads, which are not in this repository:

| What | From | To |
|---|---|---|
| League chat with labels, L2DTnH (MIT) | [irdin-pekaric/esorics26_toxicity](https://github.com/irdin-pekaric/esorics26_toxicity), the two files `2_16000_chatlogs_english_only_*_split.csv` | `data/raw/l2dtnh/` |
| Toxic-BERT (Apache 2.0) | [unitary/toxic-bert](https://huggingface.co/unitary/toxic-bert) | `models/toxic-bert/` |
| Only for the comparison (steps 5 to 8): the filter of the authors of the data (MIT) | the same repository as the chat | `models/toxic-bert-lol/` |

## Check the numbers without training (10 minutes)

The scores of the 30 filters are in `results/study/`. These commands calculate the AUCs, the intervals, the tables and the figures again. They need the League chat and Toxic-BERT, but not our filters.

```powershell
uv run python pilot/chat/amount.py report study kept
uv run python pilot/chat/secondary.py study kept
uv run python pilot/chat/study_output.py
```

## Repeat the study from zero (10 hours)

**First rename the folder `results/study`,** for example to `results/study_original`. Finished trainings and scores are skipped, and the sentences cannot change after they are scored, so with the old folder nothing would run again. Then run these in order, from this folder. The times are from our computer.

```powershell
uv run python pilot/chat/my_pairs.py final
uv run python pilot/chat/amount_queue.py keep 0,1,2,3,4
uv run python pilot/chat/amount.py score study
uv run python pilot/chat/amount.py report study kept
uv run python pilot/chat/explain.py lol
uv run python pilot/chat/published.py study
uv run python pilot/chat/published.py league
uv run python pilot/chat/extra_messages.py study
uv run python pilot/chat/all_scores.py study
uv run python pilot/chat/secondary.py study kept
uv run python pilot/chat/study_output.py
uv run python pilot/chat/pairs_training.py study train 0,1,2,3,4
uv run python pilot/chat/pairs_training.py study report
uv run python pilot/chat/pairs_training_more.py study
uv run python pilot/chat/turret.py study
uv run python pilot/chat/retrain.py current 0
uv run python pilot/chat/retrain.py current 1
uv run python pilot/chat/retrain.py current 2
uv run python pilot/chat/chair.py study
uv run python pilot/chat/false_positives.py main
uv run python pilot/chat/tradeoff.py study
uv run python pilot/chat/where_it_falls.py study
uv run python pilot/chat/words_that_differ.py study
uv run python pilot/chat/two_filters.py study
uv run python pilot/chat/amount_queue.py recipe 0,1,2,3,4
uv run python pilot/chat/recipe.py score study
uv run python pilot/chat/recipe.py report study
uv run python pilot/chat/amount_queue.py longer 0,1,2,3,4
uv run python pilot/chat/longer.py score study
uv run python pilot/chat/longer.py report study
uv run python pilot/chat/false_positives.py all
uv run python pilot/chat/ways_compared.py study
uv run python pilot/chat/review_checks.py study
uv run python pilot/chat/figures.py weights
uv run python pilot/chat/figures.py
```

| Step | What it does | Time |
|---|---|---|
| 1 | puts the answers of the three people together and keeps the pairs where all agree | seconds |
| 2 | the 30 trainings, one at a time | 5 hours |
| 3 | scores the sentences with every filter, and calculates the weight of every word (Shapley values) | 2 hours |
| 4 | the AUCs and their intervals (cluster bootstrap) | 7 minutes |
| 5 to 8 | the published filter and the sentences outside the test | some minutes |
| 9 and 10 | the secondary analyses | 10 minutes |
| 11 | the answer, the tables and the figures of the report | seconds |
| 12 | the extra test: 50 short trainings with some of the pairs | 1.7 hours |
| 13 and 14 | the result of the extra test, and three descriptions added after it | seconds |
| 15 | four messages sent after the results, only as examples | 1 minute |
| 16 to 18 | three trainings with the recipe of the authors of the data, only for step 19 | not measured |
| 19 | why the published filter is better at League chat, and one more example | 1 minute |
| 20 | who is flagged without a reason: harmless messages and players without any toxic message | 1 minute |
| 21 | wrong flags avoided against threats missed, and if a stricter line alone does the same | 30 seconds |
| 22 | where the fall of the scores comes from: the verb, the other words, or the starting point of the filter | seconds |
| 23 | how much the words that only one side has ("lane", "address") push the score, and how often they are in the training | 4 minutes |
| 24 | the original filter and the trained one used together, with the same share of wrong flags | 1 minute |
| 25 to 27 | 15 trainings like the authors of the data (new output, up to six epochs, the best one kept), their scores and the comparison with the main study | 3.6 hours, 1 minute and 3 minutes |
| 28 to 30 | the same for our own training with three times more steps | 5.5 hours, 2 minutes and 2 minutes |
| 31 | step 20 again, also for the filters of steps 25 to 30 | 1 minute |
| 32 | the two other ways of training, one against the other | 1 minute |
| 33 | the checks that the reviewers of the draft asked for: whole verbs, insults, the original filter in the extra test, equal strictness | seconds |
| 34 and 35 | the weight of every word in one pair, and the figures of the report | 1 minute |

Step 2 works only on Windows, because it waits while a League match is open or the memory is short. On other systems, run each training alone: `uv run python pilot/chat/amount.py 125 0 keep` (messages, seed). If something stops, the same command continues where it was.

Two more programs give facts that the report uses: `training_check.py` (near copies, overfitting) and `training_facts.py` (how often "kill" is in the training messages and in the whole dataset).

## Where things are

| Folder | What is there |
|---|---|
| `pilot/chat/` | the programs of the study. Each one explains itself at the top |
| `data/chat/` | the sentences, and the answers of the three people as numbers, without names |
| `results/study/` | every score, table and training record |
| `report/` | the report and its figures |
| `docs/` | the [plan with the rules fixed before the results](docs/experiment-plan.md), the [steps of the training](docs/training-steps.md), the [sources](docs/sources.md) and the [mistakes that were found](docs/error-log.md) |
| `pilot/`, `docs/ideas/`, `docs/debates/` | earlier tests of this and other ideas |

The sentences are invented. Some are insults or threats, because that is what the study tests.
