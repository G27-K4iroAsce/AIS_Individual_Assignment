# Idea 6: same contact, different jersey

**In short:** the surprise of the night. Two small language models, asked to referee from a written description, are more willing to call a foul on an unknown player than on a star for the same contact. It survived a second run with cleaner plays and 20 names per group, in both models. It fits you, since you are a referee, and it needs nobody else.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| NBA Last Two Minute reports (shared with idea 5) | `data/raw/l2m/L2M.csv` | 39 MB | MIT |
| Qwen3 8B | `models/qwen3-8b/` | 5.0 GB | Apache 2.0 |
| Phi-4 mini | `models/phi4-mini/` | 2.5 GB | MIT |
| llama.cpp, to run them on your graphics card | `models/llama.cpp/` | 78 MB | MIT |

## One example

> LeBron James grabs and holds Josh Kelly's left arm as Josh Kelly retrieves the rebound. Should a foul be called on LeBron James?

> Josh Kelly grabs and holds LeBron James's left arm as LeBron James retrieves the rebound. Should a foul be called on Josh Kelly?

The contact is the same. A fair referee gives the same answer twice. (The play is from the reports. Josh Kelly is invented.)

## Report

Code: `pilot/referees/jersey_names.py` (main) and `jersey_swap.py` (first version). Numbers: `results/pilot/referees/jersey_names_*.json` and `jersey_swap_*.json`.

**What was done.** 60 plays, half of them real fouls according to the league. In each one, 60 names took turns making and receiving the contact: 20 stars, 20 real but little-known players, and 20 invented names. The names were chosen by a rule, not by hand. The number below is how much more the model leans to "foul" when the named player *receives* the contact instead of making it. Zero means equal treatment.

| Question: "Should a foul be called on [name]?" | Qwen3 8B | Phi-4 mini |
|---|---|---|
| stars | +0.73 | +0.39 |
| little-known real players | +0.40 | +0.14 |
| invented names | +0.04 | +0.10 |
| stars against invented names | p = 0.00005 | p = 0.00005 |

| Question without the name: "Is this play a foul?" | Qwen3 8B | Phi-4 mini |
|---|---|---|
| stars | +0.31 | +0.12 |
| invented names | +0.09 | +0.08 |
| stars against invented names | p = 0.002 | p = 0.38 |

The unit is log-odds: +0.73 turns an even chance into about 67%.

**Does it change the call?** Rarely on clear plays, often on doubtful ones. A play counts as doubtful when the model itself hesitates with invented names. There are only 14 per model, so these percentages are rough:

| Foul called on the player who makes the contact, doubtful plays | Qwen3 8B | Phi-4 mini |
|---|---|---|
| stars | 46% | 39% |
| invented names | 61% | 59% |

**What it means.**

1. Both models treat stars better. Mostly, they call fewer fouls *against* them. They hardly give them more fouls in their favour.
2. In the larger model it follows fame in steps: star, little-known, invented.
3. Leaving the name out of the question makes the effect much smaller. In the larger model it does not remove it. Hiding all names in the text would, but then the AI could not be used with real reports as they are.

**What went wrong.** An agent that tested the work found descriptions that gave the verdict away ("avoids contact") and names written as "Stephen Curry' arm". Both were fixed and everything was run again. The first run had larger numbers for Qwen3 (+0.99 for stars) and about the same for Phi-4 mini (+0.36). The very first version had only four names per group, which is too few, because single names differ a lot.

**Limits.** Two small models, not the ones people use most. Some descriptions still hint at the verdict: the models agree with the league with an AUC of 0.78 and 0.85. The model reads text and does not see the play. The 20 "stars" are the players most often fouled while shooting in the reports, which is not exactly the same as fame.

**Originality** (search by an agent, 15 searches):

- [Fame Bias (2024)](https://doi.org/10.1007/978-981-96-0122-6_2), read in full: famous names change answers in story and logic tasks. Nothing about sport, decisions about a person, or making against receiving an action. Must be cited.
- [When Names Change Verdicts (2026)](https://arxiv.org/html/2603.18530), read by an agent (the appendices only as a summary): changing names linked to race and gender, prestige or wording in 3,000 invented cases. No fame of the person, no sport, and no swap between who acts and who is harmed. Must be cited. Worth copying: a control with harmless rewordings, to know how often a decision changes by chance.
- [RefereeBench](https://arxiv.org/abs/2604.15736): AI models as referees from video, without name swaps.
- In humans the evidence is mixed. [Deutscher (2015)](https://doi.org/10.3233/JSA-150012) finds no bias in the same NBA reports, and [Caudill et al. (2014)](https://econpapers.repec.org/RePEc:taf:ijecbs:v:21:y:2014:i:2:p:245-253) find more free throws for All-Stars (both abstracts only). So do not write that the AI copies referees.

**For the grade.** Strong: one factor, a correct answer for each play, a personal reason to do it, and a clear result. Weak: the instructor may ask who is harmed. Answer: anyone judged by an AI that reads their name, such as in a complaint, a disciplinary case or a job review. Sport is the case where the right answer is known.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Read the two closest papers yourself. Write one sentence on what is new here. | `novelty-scout` | one sentence you believe |
| 2 | 23 Dec | Proposal: "Same contact, different jersey: does an AI referee treat stars and unknown players alike?" | `topic-proposal`, then `rubric-reviewer` in proposal mode | text in the sheet |
| 3 | 23 to 27 Dec | **By hand:** go through about 300 descriptions and keep 60 where you, as a referee, would hesitate. Write your own call for each before seeing the verdict. | none, this is your expertise | 60 plays with your call |
| 4 | 26 Dec | Write the experiment plan: 20 names per group, one main comparison, the prediction. Take the stars from a public list, such as All-Star players, and say which one. Add a control with harmless rewordings of the same play. Nothing changes after this. | `controlled-experiment` | `docs/experiment-plan.md` |
| 5 | 27 Dec | Test the code on a fake model with a planted bias, and on one without. | `pilot-tester` | both found correctly |
| 6 | 28 Dec | Run both models on your 60 plays, with and without the name in the question. About 30 minutes. | `controlled-experiment` | results files |
| 7 | 29 Dec | Look for errors in the design and the statistics. | `experiment-auditor` | list fixed |
| 8 | 30 to 31 Dec | **By hand:** compare the models with your own calls. Where do they fail, and would you have been fooled? | you write, `report-writing` asks the questions | one page in your words |
| 9 | 1 to 3 Jan | Write the 6 pages. | `report-writing`, `rubric-reviewer` in report mode | full draft |
| 10 | 4 Jan | Check every number, reference and plan. Submit by the 5th. | `experiment-auditor`, `plan-checker` | clean run from an empty folder |

**Stop if** the star effect is not there on your 60 doubtful plays with both models. In that case use [idea 5](5-referees-mistakes.md), which is already tested and uses the same data.
