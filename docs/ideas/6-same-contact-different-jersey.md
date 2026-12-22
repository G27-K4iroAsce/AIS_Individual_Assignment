# Idea 6: same contact, different jersey

**In short:** the surprise of the night. Two small language models, asked to referee from a written description, call fewer fouls on a star than on an unknown player for the same contact. It appeared in every test where the question names the player, and it almost disappears when the question does not. It fits you, since you are a referee. The effect on final decisions is small, and one paper has to be read before proposing it.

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

**What was done.** 40 plays, half of them real fouls according to the league. In each one, 60 names took turns making and receiving the contact: 20 stars, 20 real but little-known players, and 20 invented names. The names were chosen by a rule, not by hand. The number below is how much more "foul" the model leans when the named player *receives* the contact instead of making it. Zero means equal treatment.

| Question: "Should a foul be called on [name]?" | Qwen3 8B | Phi-4 mini |
|---|---|---|
| stars | +0.99 | +0.36 |
| little-known real players | +0.45 | +0.10 |
| invented names | +0.15 | +0.09 |
| stars against invented names | p = 0.00005 | p = 0.0002 |

| Question: "Is this play a foul?" | Qwen3 8B | Phi-4 mini |
|---|---|---|
| stars | +0.38 | +0.11 |
| invented names | +0.21 | +0.10 |
| stars against invented names | p = 0.06 | p = 0.84 |

The unit is log-odds: +0.99 turns an even chance into about 73%.

**What it means.**

1. The models protect stars, in both model families.
2. In the larger one it follows fame in steps: star, little-known, invented.
3. Leaving the name out of the question removes most of it. That is a simple protection, and a result you could defend in the discussion.

**How often does it change the call?** Not often. With Qwen3, a star who makes the contact is called for a foul in 58% of the answers, and an invented player in 65%. Most plays are clear, and there the name changes nothing. The final study should use plays that a referee finds doubtful.

**First version.** With four names per group, single names differed a lot (Curry +2.43, Durant +0.64). Phi-4 mini reacted to celebrities such as Brad Pitt as much as to stars. That is why the second version uses 20 names.

**Limits.** Two small models, not the ones people use most. Many descriptions still hint at the verdict: the models agree with the league with an AUC of about 0.93. The model reads text and does not see the play.

**Originality** (search by an agent, 15 searches):

- [Fame Bias (2024)](https://doi.org/10.1007/978-981-96-0122-6_2), read in full: famous names change answers in story and logic tasks. Nothing about sport, decisions about a person, or making against receiving an action. Must be cited.
- [When Names Change Verdicts (2026)](https://arxiv.org/abs/2603.18530), abstract read: names and prestige change decisions in 3,000 invented cases. Must be cited.
- [RefereeBench](https://arxiv.org/abs/2604.15736): AI models as referees from video, without name swaps.
- In humans the evidence is mixed. [Deutscher (2015)](https://doi.org/10.3233/JSA-150012) finds no bias in the same NBA reports, and [Caudill et al. (2014)](https://econpapers.repec.org/RePEc:taf:ijecbs:v:21:y:2014:i:2:p:245-253) find more free throws for All-Stars (both abstracts only). So do not write that the AI copies referees.

**For the grade.** Strong: one factor, a correct answer for each play, a personal reason to do it, a clear result and a simple fix. Weak: the instructor may ask who is harmed. Answer: anyone judged by an AI that reads their name, such as in a complaint, a disciplinary case or a job review. Sport is the case where the right answer is known.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Read the two closest papers. Write one sentence on what is new here. | `novelty-scout` | one sentence you believe |
| 2 | 23 Dec | Proposal: "Does an AI referee treat stars and unknown players alike, and does hiding the name fix it?" | `topic-proposal`, then `rubric-reviewer` in proposal mode | text in the sheet |
| 3 | 23 to 27 Dec | **By hand:** go through about 300 descriptions and keep 60 where you, as a referee, would hesitate. Write your own call for each before seeing the verdict. | none, this is your expertise | 60 plays with your call |
| 4 | 26 Dec | Write the experiment plan: 20 names per group, one main comparison, the prediction. Nothing changes after this. | `controlled-experiment` | `docs/experiment-plan.md` |
| 5 | 27 Dec | Test the code on a fake model with a planted bias, and on one without. | `pilot-tester` | both found correctly |
| 6 | 28 Dec | Run both models on the 60 plays, with and without the name in the question. About 30 minutes. | `controlled-experiment` | results files |
| 7 | 29 Dec | Look for errors in the design and the statistics. | `experiment-auditor` | list fixed |
| 8 | 30 to 31 Dec | **By hand:** compare the models with your own calls. Where do they fail, and would you have been fooled? | you write, `report-writing` asks the questions | one page in your words |
| 9 | 1 to 3 Jan | Write the 6 pages. | `report-writing`, `rubric-reviewer` in report mode | full draft |
| 10 | 4 Jan | Check every number, reference and plan. Submit by the 5th. | `experiment-auditor`, `plan-checker` | clean run from an empty folder |

**Stop if** the star effect is not there on your 60 doubtful plays with both models. In that case use idea 1.
