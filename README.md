# When a toxicity filter learns from League of Legends chat, does it still notice real threats?

Individual assignment, Artificial Intelligence and Society, Master's in Artificial Intelligence, University of Porto, 2026/27.

"i know your **cds** i will destroy you now" is about the game. "i know your **address** i will destroy you now" is a threat. We train the filter Toxic-BERT with 0, 125, 250, 500, 1,000, 2,000 and 7,981 League messages, and ask each time if it still puts the threats above the game talk.

**Result:** more League chat makes the filter better at League (AUC from 0.864 to 0.937), but at no amount better at real threats (0.593 before, 0.535 with all the messages). Tables: [results/study/tables.md](results/study/tables.md).

## What you need

- [uv](https://docs.astral.sh/uv/). It installs Python and the exact versions in `uv.lock`: `uv sync`.
- 5 GB of free memory and 8 GB of disk. No graphics card is needed. Everything was done on Windows 11 with a CPU.
- Two downloads, which are not in this repository:

| What | From | To |
|---|---|---|
| League chat with labels, L2DTnH (MIT) | [irdin-pekaric/esorics26_toxicity](https://github.com/irdin-pekaric/esorics26_toxicity), the two files `2_16000_chatlogs_english_only_*_split.csv` | `data/raw/l2dtnh/` |
| Toxic-BERT (Apache 2.0) | [unitary/toxic-bert](https://huggingface.co/unitary/toxic-bert) | `models/toxic-bert/` |
| Only for the comparison: the filter of the authors of the data (MIT) | the same repository as the chat | `models/toxic-bert-lol/` |

## Repeat the study

Run these in order, from this folder. The times are from our computer.

```powershell
uv run python pilot/chat/my_pairs.py final
uv run python pilot/chat/amount_queue.py keep 0,1,2,3,4
uv run python pilot/chat/amount.py score study
uv run python pilot/chat/amount.py report study kept
uv run python pilot/chat/published.py study
uv run python pilot/chat/published.py league
uv run python pilot/chat/extra_messages.py study
uv run python pilot/chat/all_scores.py study
uv run python pilot/chat/secondary.py study kept
uv run python pilot/chat/study_output.py
```

| Step | What it does | Time |
|---|---|---|
| 1 | puts the answers of the three people together and keeps the pairs where all agree | seconds |
| 2 | the 30 trainings, one at a time | 5 hours |
| 3 | scores the sentences with every filter, and calculates the weight of every word (Shapley values) | 2 hours |
| 4 | the AUCs and their intervals (cluster bootstrap) | 7 minutes |
| 5 to 7 | the published filter and the sentences outside the test | 2 minutes |
| 8 and 9 | the secondary analyses | 10 minutes |
| 10 | the answer, the tables and the figures of the report | seconds |

If you only want to check the numbers, start at step 9: the scores are already in `results/study/`. Finished trainings and scores are skipped, so the same command continues where it stopped.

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
