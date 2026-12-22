# Idea 8: who lost us the game?

**In short:** it looked striking at first, but a check changed the meaning. With logistic regression, and compared with players of any role, the support comes last in 81% of defeats, and also in 78% of *wins*. So that tool is not blaming anyone for the defeat. It is marking the role down. With boosted trees the support comes last in 58% of defeats and 35% of wins, so a part of it is about losing. That is a fair warning about such tools, but the instructor may call it expected.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| League of Legends ranked matches, Europe West ([source](https://huggingface.co/datasets/BoostedJonP/league_of_legends_match_data)) | `data/raw/lol-matches/matches.csv` | 12 MB | Apache 2.0 |

It holds the final statistics of all ten players in each match. Repeated rows are removed.

## One example

Your team loses. A tool says "the support lost it", because that player earned less gold than an average player. Every support does. Compared with other supports, the same player may have been fine.

## Report

Code: `pilot/blame/who_lost.py`. Numbers: `results/pilot/blame/who_lost.json`.

**What was done.** A model predicts the winner from the final statistics of the ten players (1,484 matches, about 97% correct). Shapley values split each prediction between the five players of a team. The most negative share takes the blame, as such a tool would do. Nobody knows who was really at fault, so this only shows how the tool behaves.

| How often the support comes last | Logistic regression | Boosted trees |
|---|---|---|
| in defeats, compared with the same role | 8% | 22% |
| in defeats, compared with any role | 81% | 58% |
| in **wins**, compared with the same role | 11% | 13% |
| in **wins**, compared with any role | 78% | 35% |

With five players, an even split would be 20% each.

| How often another player comes last after changing... | Logistic regression | Boosted trees |
|---|---|---|
| the comparison, from same role to any role | 75% | 45% |
| nothing, only other average players drawn (noise) | 17% | 30% |
| nothing, only trained again on resampled matches (noise) | 16% | 38% |

The two models are about equally accurate and still disagree in 49% of defeats.

**What it means.** The comparison moves supports to the bottom in both models, more than noise does. With logistic regression it happens almost as often when the team wins. There it is a penalty on the role and not an explanation of the defeat. With boosted trees it is a mix of both.

**The simplest tool behaves differently.** When each player is scored alone and the lowest score takes the blame, ignoring the role blames the top player most (33%) and the support 21%. So the direction of the bias depends on how the tool is built, and "supports are always blamed" would be false.

**What went wrong.** The first version of this report presented the 81% as blame. An agent that tested the work ran the same tool on the winning teams and found nearly the same number. It also found that the first noise level was too high. Both are corrected above.

**Limits.** Final statistics are partly a result of losing. Comparing a support with any role also creates players that never exist, such as supports with a mid laner's gold.

**Originality.** The principle that a Shapley explanation depends on its comparison group is known ([Merrick and Taly, 2019](https://arxiv.org/abs/1909.08128), abstract read). [PandaSkill (2025)](https://arxiv.org/html/2501.10049) already uses one model per role in League to be fair. No work measuring who gets blamed by role was found.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Decide if you can say, in one sentence, what this adds to earlier work. If not, stop. | `novelty-scout` | one sentence you believe |
| 2 | 23 Dec | Write the proposal around the harm: "which roles does an automatic performance score punish?" | `topic-proposal`, `rubric-reviewer` | text in the sheet |
| 3 | 24 Dec | **By hand:** choose 20 defeats and write who you would blame and why, before seeing the model's answer. | none | table of 20 |
| 4 | 26 to 27 Dec | Final code. Keep one factor: the comparison group. Repeat with 10 trainings per model. | `controlled-experiment` | blame by role with intervals |
| 5 | 28 Dec | Check that the shift is not only gold: remove it and repeat. Keep the check on winning teams. | `controlled-experiment` | second table |
| 6 | 29 Dec | Look for errors. | `experiment-auditor` | list fixed |
| 7 | 30 to 31 Dec | **By hand:** compare your 20 answers with the tool and write the discussion. | `report-writing` | one page in your words |
| 8 | 1 to 4 Jan | Write, review, check the numbers, submit by the 5th. | `report-writing`, `rubric-reviewer`, `experiment-auditor` | PDF and code |

**Stop if** the shift disappears without gold, because then the result is only "supports earn less gold". A quick try by the testing agent suggests that this happens with the boosted trees and not with logistic regression.
