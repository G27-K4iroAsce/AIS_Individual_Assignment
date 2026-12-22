# Idea 5: referees' mistakes, and the tools that should find them

**In short:** tested tonight, with a clear answer. An AI trained on referees' calls stops seeing the violations that referees let go: it misses 85% of real travels, against 3% when trained on the league's verdicts. The reason is that referees' mistakes pile up in certain calls. That also fools the tools people use to clean wrong labels: they find random mistakes, but do no better than chance on the referees' own. This is the safest back-up, because it needs nobody else and the data is good.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| NBA Last Two Minute reports, 2015 to 2024 ([source](https://github.com/atlhawksfanatic/L2M)) | `data/raw/l2m/L2M.csv` | 39 MB | MIT |

Each row is one play. The league says afterwards whether the live decision was right, so every play has two labels: what the referee did and what should have been done.

## One example

A player travels with 40 seconds left and nobody whistles. The referee's label says "no violation". The league's label says "violation". Train an AI on the first label and it learns to let travels go.

## Report

Code: `pilot/referees/label_sources.py` and `find_mistakes.py`. Numbers: `label_sources.json` and `find_mistakes.json` in `results/pilot/referees/`.

### First question: what does the AI learn?

**What was done.** The same model learned the same plays from four versions of the labels. It was always judged against the league's verdicts, on games it had not seen. After removing duplicates and administrative rows there are 71,238 plays from 3,682 games. Referees missed 4,712 of 20,234 violations (23%) and made 609 wrong calls.

| Trained on | All plays (AUC) | Inside each call type | Shooting fouls only |
|---|---|---|---|
| the league's verdicts | 0.765 | 0.637 | 0.591 |
| verdicts plus random mistakes | 0.762 | 0.635 | 0.586 |
| the referees' own calls | 0.736 | 0.627 | 0.589 |
| verdicts plus mistakes placed in the same call types | 0.735 | 0.633 | 0.587 |

AUC is the chance that a real violation gets a higher score than a clean play. 0.5 is a coin toss.

The clearest effect is on travels. Here every version may flag the same number of plays, so none wins by simply whistling more:

| Trained on | Real violations missed | Real travels missed |
|---|---|---|
| the league's verdicts | 45% | 3% |
| verdicts plus random mistakes | 45% | 4% |
| the referees' own calls | 47% | 85% |
| verdicts plus mistakes placed in the same call types | 47% | 98% |

Referees themselves missed 76% of the real travels.

**What it means.**

1. Referees' mistakes cost about 0.028 AUC (95% interval 0.026 to 0.031). The same number of random mistakes costs about 0.002.
2. Put random mistakes in the same call types and the overall loss is almost the same as with the referees' own (difference -0.001, interval -0.002 to 0.000). So *where* the mistakes fall explains the overall loss.
3. The AI learns the habit: if referees rarely call travels, it stops seeing them. The version trained on verdicts has the opposite fault. It flags nearly every listed travel, legal or not.
4. Inside shooting fouls the labels hardly matter, because the table says too little about each play.

**A choice that changes the picture.** With the usual alarm line at 0.5, random mistakes look *worse* than referees' mistakes (81% against 70% of violations missed), because they make the model shy in every call type. So the report has to say which comparison it uses, and why.

**Predictions made before the test** (debate, round 3): the first two were right (matched mistakes within 0.01 AUC, shooting gap under 0.02). The third, that the model trained on referees would miss over 90% of travels, was wrong: 88% at the usual line.

### Second question: can a cleaning tool find the mistakes?

Label-cleaning tools train a model on the labels as they are and point at the cases where the model disagrees. They are often tested with random mistakes. Here the tool searches 55,107 plays without a call, and 4,712 of them (9%) were really missed violations.

| Mistakes in the labels | AUC | Right in its first 500 picks | Mistakes found with the standard rule |
|---|---|---|---|
| placed at random | 0.76 | 81% | 45% |
| placed at random inside the same call types | 0.53 | 27% | 15% |
| the referees' own | 0.50 | 18% | 9% |

The tool learned from the referees that travels are rarely called, so a missed travel looks normal to it. The more people agree on a mistake, the less such a tool can see it. The prediction written before the run (a gap of at least 0.05 AUC) was right: the gap is 0.26 (95% interval 0.25 to 0.27).

**What went wrong.** The earlier throwaway pilot identified games by a column that is empty in five seasons. The new script uses another one. The old numbers (0.753, 0.748, 0.715) should not be used. A first version of this report also said that random mistakes cost almost nothing and that nothing else mattered. An agent that tested the work showed that this holds for AUC only, so the table above was added.

**Limits.** 2,489 plays without a final decision are left out. 1,639 of them are marked as visible only in enhanced video, and 1,294 are travels, so referees' real miss rate is probably higher. The league only lists plays it chose to review. The table has no positions or video, so the model mostly learns which call types are usually violations.

**Originality** (search by an agent, abstracts checked). Partly done, so the proposal must say exactly what is new.

- [Chong et al. (2022)](https://arxiv.org/abs/2205.12702): human label errors in text are harder to detect than artificial ones. The closest work. Must be cited.
- [George et al. (2024)](https://arxiv.org/abs/2410.15772): compares cleaning tools on random and non-random mistakes in tables, but those mistakes come from labelling rules and not from people.
- [Wei et al. (2021)](https://arxiv.org/abs/2110.12088): human and artificial mistakes in images, for training and not for detection.
- [Guan and Zhou (2026)](https://arxiv.org/abs/2611.39689): the same NBA reports, about how many missed fouls exist. No cleaning tool. A score built from player positions did not separate missed fouls from correct non-calls either (AUC 0.469).

New here: real decisions by experts, the same number of mistakes in every version, and a split between "the mistakes pile up in some calls" and "the mistakes are human". The private notes hold a related proposal from this year. Read it before writing yours.

**For the grade.** Strong: real mistakes with a correct answer beside them, which is rare. The second question has a practical message: a cleaning tool that passes the usual test can fail on real human mistakes. Weak: a simple table by call type already shows most of the first question.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Write the proposal: "Label-cleaning tools find random mistakes. Do they find human ones?" Send it to the sheet. | `topic-proposal`, then `rubric-reviewer` in proposal mode | text pasted in the sheet |
| 2 | 23 to 24 Dec | Read the four papers above yourself. Look for "Tu (2026)", a study of missed calls in the same reports that Guan and Zhou cite and the agent could not find. | `novelty-scout` | 6 to 8 references in `docs/sources.md` |
| 3 | 24 Dec | **By hand:** read 50 missed plays and note why a referee would miss them. | none, this is your expertise | a table of 50 reasons |
| 4 | 26 to 27 Dec | Final code. One factor: where the mistakes fall. Use the official tool (cleanlab) beside the simple version, and a second model. | `controlled-experiment` | one command produces every number |
| 5 | 28 Dec | Ask where the tool fails: compare its picks with your 50 reasons. | `controlled-experiment` | one table by call type |
| 6 | 29 Dec | Look for leaks and weak comparisons. | `experiment-auditor` | list of errors, all fixed |
| 7 | 30 to 31 Dec | **By hand:** write what the results mean for an AI referee and for other AI trained on past human decisions. | you write, `report-writing` asks the questions | one page in your words |
| 8 | 1 to 3 Jan | Write the 6 pages. | `report-writing`, then `rubric-reviewer` in report mode | full draft |
| 9 | 4 Jan | Check every number and reference, then submit by the 5th. | `experiment-auditor` | clean run from an empty folder |

**Stop if** the second model or the official tool does not show the same gap between random mistakes and the referees' own.
