# Idea 8: who lost us the game?

**In short:** the most striking pilot after the jersey swap, but close to another proposal in this course. Changing who a player is compared with moves the blame onto the support. The instructor may answer that this is expected.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| League of Legends ranked matches, Europe West ([source](https://huggingface.co/datasets/BoostedJonP/league_of_legends_match_data)) | `data/raw/lol-matches/matches.csv` | 12 MB | Apache 2.0 |

It holds the final statistics of all ten players in each match. 9,202 of its 24,618 rows are repeats and are removed.

## One example

Your team loses. A tool says "the support lost it", because that player had less gold and fewer minions than an average player. Every support does. Compared with other supports, the same player may have been fine.

## Report

Code: `pilot/blame/who_lost.py`. Numbers: `results/pilot/blame/who_lost.json`.

**What was done.** A model predicts the winner from the statistics of the ten players (1,484 matches, about 97% correct). For each defeat, Shapley values split the prediction between the five losing players. The most negative share takes the blame. This shows whether explanations agree. It never shows who was really at fault.

| Defeats where the support takes the blame | Logistic regression | Boosted trees |
|---|---|---|
| compared with players of the same role | 8% | 22% |
| compared with players of any role | 81% | 58% |

With five players, an even split would be 20% each.

| How often a different player is blamed | |
|---|---|
| logistic regression, after changing the comparison | 75% |
| logistic regression, only retrained on resampled matches | 19% |
| boosted trees, after changing the comparison | 45% |
| boosted trees, only retrained on resampled matches | 45% |
| one model or the other, equally accurate | 49% |

**What it means.** The shift towards supports appears in both models. The general disagreement is less interesting: boosted trees change their mind just as often when they are only retrained.

**The simplest tool behaves differently.** When each player is scored alone and the lowest score takes the blame, ignoring the role blames the top player most (33%) and the support 21%. So the direction of the bias depends on how the tool is built, and "supports are always blamed" would be false.

**Limits.** Final statistics are partly a result of losing. Nobody knows who was really at fault.

**Originality.** The principle that a Shapley explanation depends on its comparison group is known ([Merrick and Taly, 2019](https://arxiv.org/abs/1909.08128), abstract read). [PandaSkill (2025)](https://arxiv.org/html/2501.10049) already uses one model per role in League to be fair. No work measuring who gets blamed by role was found. The private notes hold a proposal from this year with nearly the same comparison in another sport.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Decide if you can say, in one sentence, what this adds to the similar proposal in `notes/`. If not, stop. | `novelty-scout` | one sentence you believe |
| 2 | 23 Dec | Write the proposal around the harm: "which roles does an automatic performance score punish?" | `topic-proposal`, `rubric-reviewer` | text in the sheet |
| 3 | 24 Dec | **By hand:** choose 20 defeats and write who you would blame and why, before seeing the model's answer. | none | table of 20 |
| 4 | 26 to 27 Dec | Final code. Keep one factor: the comparison group. Repeat with 10 trainings per model. | `controlled-experiment` | blame by role with intervals |
| 5 | 28 Dec | Check that the shift is not only gold and minions: remove those two and repeat. | `controlled-experiment` | second table |
| 6 | 29 Dec | Look for errors. | `experiment-auditor` | list fixed |
| 7 | 30 to 31 Dec | **By hand:** compare your 20 answers with the tool and write the discussion. | `report-writing` | one page in your words |
| 8 | 1 to 4 Jan | Write, review, check the numbers, submit by the 5th. | `report-writing`, `rubric-reviewer`, `experiment-auditor` | PDF and code |

**Stop if** the shift disappears without gold and minions, because then the result is only "supports earn less gold".
