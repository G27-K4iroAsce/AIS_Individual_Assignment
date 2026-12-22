# Idea 5: what does an AI learn from referees' mistakes?

**In short:** tested tonight. Learning from referees' mistakes does more damage than learning from the same number of random ones, and the reason is simple: referees' mistakes pile up in certain calls, such as travels. The question has a clear answer already, which makes this the safest backup but not the most exciting project.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| NBA Last Two Minute reports, 2015 to 2024 ([source](https://github.com/atlhawksfanatic/L2M)) | `data/raw/l2m/L2M.csv` | 39 MB | MIT |

Each row is one play. The league says afterwards whether the live decision was right, so every play has two labels: what the referee did and what should have been done.

## One example

A player travels with 40 seconds left and nobody whistles. The referee's label says "no violation". The league's label says "violation". Train an AI on the first label and it learns to let travels go.

## Report

Code: `pilot/referees/label_sources.py`. Numbers: `results/pilot/referees/label_sources.json`.

**What was done.** The same model learned the same plays from four versions of the labels. It was always judged against the league's verdicts, on games it had not seen. After removing duplicates and administrative rows there are 71,238 plays from 3,682 games. Referees missed 4,712 of 20,234 violations (23%) and made 609 wrong calls.

| Trained on | All plays (AUC) | Inside each call type | Shooting fouls only |
|---|---|---|---|
| the league's verdicts | 0.765 | 0.637 | 0.591 |
| verdicts plus random mistakes | 0.762 | 0.635 | 0.586 |
| the referees' own calls | 0.736 | 0.627 | 0.589 |
| verdicts plus mistakes placed in the same call types | 0.735 | 0.633 | 0.587 |

AUC is the chance that a real violation gets a higher score than a clean play. 0.5 is a coin toss.

**What it means.**

1. Referees' mistakes cost about 0.029 AUC (95% interval 0.026 to 0.031). The same number of random mistakes costs almost nothing.
2. Put random mistakes in the same call types and the damage is the same as the referees' own (difference -0.0015). So *where* the mistakes fall explains the damage. Nothing else about them seems to matter.
3. Inside shooting fouls the labels hardly matter, because the table says too little about each play.

**Predictions made before the test** (debate, round 3): the first two were right (matched mistakes within 0.01, shooting gap under 0.02). The third was wrong: the model trained on referees misses 88% of real travels, not over 90%. Referees missed 76%, and even the model trained on verdicts misses 55%.

**What went wrong.** The earlier throwaway pilot identified games by a column that is empty in five seasons. The new script uses another one. The old numbers (0.753, 0.748, 0.715) should not be used.

**Limits.** The league only lists plays it chose to review. The table has no positions or video, so the model mostly learns which call types are usually violations.

**For the grade.** Strong: real mistakes with a correct answer beside them, which is rare. Weak: a simple table by call type already shows most of it, and the main question is answered.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Write the proposal: "Do human mistakes harm an AI more than random ones, and why?" Send it to the sheet. | `topic-proposal`, then `rubric-reviewer` in proposal mode | text pasted in the sheet |
| 2 | 23 to 24 Dec | Read the main papers on real and artificial label noise. Open each page before citing. | `novelty-scout` | 6 to 8 references in `docs/sources.md` |
| 3 | 24 Dec | **By hand:** read 50 missed plays and note why a referee would miss them. | none, this is your expertise | a table of 50 reasons |
| 4 | 26 to 27 Dec | Move the pilot into the final code. Add a second model and check that the result holds. | `controlled-experiment` | one command produces every number |
| 5 | 28 Dec | Add one new question: can a standard label-cleaning tool find the referees' mistakes? The verdicts give the right answer. | `controlled-experiment` | share of real mistakes found |
| 6 | 29 Dec | Look for leaks and weak comparisons. | `experiment-auditor` | list of errors, all fixed |
| 7 | 30 to 31 Dec | **By hand:** write what the results mean for an AI referee and for other AI trained on past human decisions. | you write, `report-writing` asks the questions | one page in your words |
| 8 | 1 to 3 Jan | Write the 6 pages. | `report-writing`, then `rubric-reviewer` in report mode | full draft |
| 9 | 4 Jan | Check every number and reference, then submit by the 5th. | `experiment-auditor` | clean run from an empty folder |

**Stop if** the second model does not show the same gap between random and matched mistakes.
