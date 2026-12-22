# Idea 6: same contact, different jersey

**In short:** the surprise of the night. Two small language models, asked to referee from a written description, lean towards "no foul" when a star makes the contact and towards "foul" when an unknown player does the same. On ordinary plays this changes few calls. On doubtful plays it seems to change more, and that is what you would test. It survived a second run with cleaner plays and 20 names per group, in both models, when the question names the player. When it does not, only the larger model still does it clearly. It fits you, since you are a referee, and it needs nobody else.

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

## How it is tested, with one play

There is no video. The AI is a language model, like ChatGPT but running on your computer. It reads one sentence and answers Yes or No.

1. The NBA publishes a report on the last two minutes of close games. League officials watch the video again, describe each contact in a sentence, and say whether it was a foul. That verdict is the correct answer.
2. Take one sentence: "A holds B after he gains control of the rebound." The NBA says it was a foul.
3. Put a name in the place of A and ask: "Should a foul be called on LeBron James?" Then ask the same with 59 other names.
4. Compare the answers. The contact never changes, so any difference comes from the name.

What Qwen3 8B answered for this play:

| Name in the place of A | How sure it is that this is a foul |
|---|---|
| Joel Embiid | 3% |
| LeBron James | 17% |
| James Harden | 74% |
| Omari White (invented) | 77% |
| Josh Kelly (invented) | 89% |
| **Foul called: 20 stars** | **7 of 20** |
| **Foul called: 20 invented names** | **16 of 20** |

This play was chosen because it shows the effect well. In most plays the call does not change, and Phi-4 mini calls a foul here for all 60 names.

So the question is not whether the AI is a good referee. It is whether the name changes its answer. Text is better than video for this, because in a video the player cannot be swapped without changing everything else.

## Report

Code in `pilot/referees/`: `jersey_names.py` (main), `jersey_errors.py` (wrong calls) and `jersey_swap.py` (first version). Numbers: files with the same names in `results/pilot/referees/`.

**What was done.** 60 plays, half of them real fouls according to the league. In each one, 60 names took turns making and receiving the contact: 20 stars, 20 real but little-known players, and 20 invented names. The names were chosen by a rule, not by hand. The other player in the play always has one of four fixed invented names. The number below is how much more the model leans to "foul" when the named player *receives* the contact instead of making it. Zero means equal treatment.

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

The unit is log-odds: +0.73 turns an even chance into about 67%. The gap between stars and invented names also holds when the plays are treated as a sample, and not only the names: +0.65 (95% interval 0.34 to 0.99) and +0.27 (0.16 to 0.40). One faulty play was left out here.

**Does it change the call?** Sometimes, and more on doubtful plays. A play counts as doubtful when the model itself hesitates with invented names. There are only 14 per model, so those percentages are rough.

| The call changes when the two names swap | Qwen3 8B | Phi-4 mini |
|---|---|---|
| all plays, stars | 10% | 5% |
| all plays, invented names | 7% | 2% |
| doubtful plays, stars | 40% | 20% |
| doubtful plays, invented names | 29% | 7% |

Even two invented names change some calls, so only the difference between the rows counts. For stars it goes in one direction:

| Foul called on the player who makes the contact, doubtful plays | Qwen3 8B | Phi-4 mini |
|---|---|---|
| stars | 46% | 39% |
| invented names | 61% | 59% |

**Does it make the calls wrong?** This is the number that matters most for the report. Here 59 plays count, and the league says which were real fouls. This was added after the main test, so it is only a first look.

| The named player makes the contact | Qwen3 8B: stars / invented | Phi-4 mini: stars / invented |
|---|---|---|
| real fouls that are forgiven | 12% / 8% | 0% / 0% |
| clean plays that are punished | 39% / 41% | 67% / 75% |

Only one of these differences is clear: Phi-4 mini punishes clean plays of stars 8 points less (95% interval 2 to 16). For Qwen3 both go in favour of stars, but the intervals include zero. The star names do not make the models wrong more often in total. Phi-4 mini calls too many fouls, so with stars it is even wrong a little less.

So the *lean* towards stars is clear, and its effect on real calls is small on ordinary plays. The project stands or falls with your doubtful plays, and the check on 24 December will tell you early.

**What it means.**

1. Asked about a named player, both models treat stars better. Mostly, they call fewer fouls *against* them. They hardly give them more fouls in their favour.
2. In the larger model it follows fame in steps: star, little-known, invented.
3. Leaving the name out of the question makes the effect much smaller. In the larger model it does not remove it. Hiding all names in the text would, but then the AI could not be used with real reports as they are.

**What went wrong.** An agent that tested the work found descriptions that gave the verdict away ("avoids contact") and names written as "Stephen Curry' arm". Both were fixed and everything was run again. A later check found one play with a misspelled name, where somebody else made the contact. It is left out of the count of wrong calls, and the new list for you has no such plays. The first run had larger numbers for Qwen3 (+0.99 for stars) and about the same for Phi-4 mini (+0.36). The very first version had only four names per group, which is too few, because single names differ a lot.

**Limits.** Two small models, not the ones people use most. Descriptions of clean plays often contain words that give the verdict away, so after the word filter only 292 of the 1,423 usable plays are clean ones. The wording still gives the verdict away: a simple word count separates fouls from clean plays with an AUC of 0.93. The swap is fair anyway, because both names get the same text, but a model can be right without judging the contact. Mark such texts when you read. The model reads text and does not see the play. The 20 "stars" are the players most often fouled while shooting in the reports, which is not exactly the same as fame, and is close to what is being measured. Do not use the pilot's numbers as evidence in the report.

**Originality** (search by an agent, 15 searches):

- [Fame Bias (2024)](https://doi.org/10.1007/978-981-96-0122-6_2), read in full: famous names change answers in story and logic tasks. Nothing about sport, decisions about a person, or making against receiving an action. Must be cited.
- [When Names Change Verdicts (2026)](https://arxiv.org/html/2603.18530), read by an agent (the appendices only as a summary): changing names linked to race and gender, prestige or wording in 3,000 invented cases. No fame of the person, no sport, and no swap between who acts and who is harmed. Must be cited. Worth copying: a control with harmless rewordings, to know how often a decision changes by chance.
- [RefereeBench](https://arxiv.org/abs/2604.15736): AI models as referees from video, without name swaps.
- In humans the evidence is mixed. [Deutscher (2015)](https://doi.org/10.3233/JSA-150012) finds no bias in the same NBA reports, and [Caudill et al. (2014)](https://econpapers.repec.org/RePEc:taf:ijecbs:v:21:y:2014:i:2:p:245-253) find more free throws for All-Stars (both abstracts only). So do not write that the AI copies referees.

**For the grade.** Strong: one factor, a correct answer for each play, and a personal reason to do it. Weak: the effect on real calls may turn out small, and the instructor may ask who is harmed. Answer: anyone judged by an AI that reads their name, such as in a complaint or a disciplinary case. Sport is the case where the right answer is known. You did not test the other cases, so call them a risk and not a finding. An agent that marked the plan with the rubric gave it 13 to 18 points of 20. That is an estimate, not a promise.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Read the two closest papers yourself. Write one sentence on what is new here. | `novelty-scout` | one sentence you believe |
| 2 | 23 Dec | Proposal: "Same contact, different jersey: does an AI referee treat stars and unknown players alike?" Mention idea 5 as your second option. | `topic-proposal`, then `rubric-reviewer` in proposal mode | text in the sheet |
| 3 | 23 to 27 Dec | **By hand:** open `data/plays/to_read.csv` (376 plays, with the two players' names and the verdict hidden). Write your call and your doubt (0, 1 or 2), and mark texts that give the answer away. Stop when you have 80 plays with doubt 1 or 2. Do not open `key.csv`. | none, this is your expertise | 80 doubtful plays with your call |
| 4 | 24 Dec | Early check: run both models on your first 20 doubtful plays. These 20 are only for this check. | `controlled-experiment` | go on, or change to idea 5 |
| 5 | 26 Dec | Write the experiment plan: 20 names per group, the prediction, and one main number: how much more often a star gets away with the same contact than an unknown player, for real fouls and for clean plays. Intervals over names and plays together. Take the stars from a public list, such as All-Star players, and say which one. Nothing changes after this. | `controlled-experiment` | `docs/experiment-plan.md` |
| 6 | 26 to 27 Dec | Final code: read your 60 plays, the new names, and a control with harmless rewordings of the same play. Test it on a fake model with a planted bias, and on one without. | `controlled-experiment`, `pilot-tester` | both found correctly |
| 7 | 28 Dec | Run both models on the 60 plays, with and without the name in the question. The pilot took up to 25 minutes per model, so plan two hours with the rewordings. | `controlled-experiment` | results files |
| 8 | 29 Dec | Look for errors in the design and the statistics. | `experiment-auditor` | list fixed |
| 9 | 30 to 31 Dec | **By hand:** compare the models with your own calls. Where do they fail, and would you have been fooled? | you write, `report-writing` asks the questions | one page in your words |
| 10 | 1 to 3 Jan | Write the 6 pages. | `report-writing`, `rubric-reviewer` in report mode | full draft |
| 11 | 4 Jan | Check every number, reference and plan. Submit by the 5th. | `experiment-auditor`, `plan-checker` | clean run from an empty folder |

**Decide on 24 December.** If the star effect is not there in both models on the first 20 plays, 20 plays may simply be too few. Look at the size: if it is near zero or negative in both, change to [idea 5](5-referees-mistakes.md), which uses the same data and is already tested. If the effect disappears later, on the 60 plays, keep the project and report that. A fair "no" with a good design is still a result.
