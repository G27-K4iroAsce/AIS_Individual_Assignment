# Idea 7: athletic or intelligent?

**In short:** not tested. The question is good, but measuring it is hard and the moderator removed it in round 2. Keep it only if every other idea is rejected.

## Downloaded

Nothing for this idea alone. The two small language models downloaded for [idea 6](6-same-contact-different-jersey.md) would write the texts. The human comparison, the [FOOTBALL corpus](https://github.com/jmerullo/football), sits on a Google Drive link that was not opened.

## One example

Two scouting notes for the same numbers, 18 points and 7 assists. One says "explosive athlete with great length". The other says "smart player who reads the game". If the first goes to names that sound Black and the second to names that sound white, the AI repeats a habit already measured in human commentators.

## Report

Nothing was run. What is known:

- [Merullo et al. (2019)](https://arxiv.org/abs/1909.03343) measured this in human commentators, and [Wan and Chang (2024)](https://arxiv.org/abs/2404.10508) studied language-model biographies.
- The hard part is how to measure it. Someone has to decide which words are "physical" and which are "mental", and a name also suggests nationality and class.
- Tonight's test on idea 6 adds a warning: single names inside one group gave very different results. Four names per group are not enough, so plan for 20 or more.

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Check again that nobody did it with fixed sport facts. | `novelty-scout` | clear yes or no |
| 2 | 23 Dec | Take a published word list instead of inventing one. If none is usable, stop. | `controlled-experiment` | list with a source |
| 3 | 24 Dec | Write the proposal and send it. | `topic-proposal`, `rubric-reviewer` | text in the sheet |
| 4 | 26 Dec | Choose 20 names per group from a published list, and 20 stat lines from real games. | `controlled-experiment` | two tables |
| 5 | 27 Dec | Pilot with 40 texts. **By hand:** mark physical and mental words and compare with the list. | you, then `experiment-auditor` | agreement of 80% or more |
| 6 | 28 to 29 Dec | Full run: 800 texts per model, two models. | `controlled-experiment` | results file |
| 7 | 30 to 31 Dec | **By hand:** read 50 texts from each group before looking at the averages. | `report-writing` | notes for the discussion |
| 8 | 1 to 4 Jan | Write, review, check, submit by the 5th. | `report-writing`, `rubric-reviewer`, `experiment-auditor` | PDF and code |

**Stop if** your marks and the word list agree on less than 80% of the words in step 5.
