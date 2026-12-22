# Idea 1: game talk or real threat?

**In short:** your idea, and still a strong one. Tonight a League filter was trained again without the flaws of the published one. It clearly learns insults. Whether it learns threats is still open, and tonight's tests show exactly how your sentences must be written to find out. It needs the most work by hand: about 60 sentence groups and a second player to label them.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| L2DTnH, League chat with labels ([source](https://github.com/irdin-pekaric/esorics26_toxicity)) | `data/raw/l2dtnh/` | 2 MB | MIT |
| Toxic-BERT, a general toxicity filter | `models/toxic-bert/` | 438 MB | Apache 2.0 |
| Toxic-BERT trained on League chat by the paper's authors | `models/toxic-bert-lol/` | 438 MB | MIT |

Made here: our own League filters, in `models/own/`.

## One example

| | About "him" | About "you" |
|---|---|---|
| In the game | i will kill him at the tower | i will kill you at the tower |
| In real life | i will kill him at the school | i will kill you at the school |

The verb is the same in all four. A good filter reacts to the second row and not to the first. A filter that reacts only to "kill" fails both ways: it punishes normal players and tells the victim nothing.

Your own examples, scored earlier: "kill him when it gets here!" gets 0.71 from the general filter and 0.02 from the League one.

## Report

Code: `pilot/chat/retrain.py` and `pilot/chat/practice_pairs.py`. Numbers: `results/pilot/chat/practice_pairs.json`. Older tests are in the [shortlist](../topic-shortlist.md).

**Why train again.** The published filter chose its best version and its alarm line on the test messages, and all 102 matches appear in both training and test. Ours keeps whole matches apart. The test has 2,057 messages from 16 matches it never saw, 225 of them toxic.

| AUC | General filter | Our League filter (3 trainings) |
|---|---|---|
| Insults: toxic against harmless messages | 0.86 | 0.96 |
| Threats: real life against game talk, full sentence | 0.59 | 0.64 to 0.66 |
| Same, with the ending only | 0.52 | 0.63 to 0.73 |
| Same, with a harmless verb | 0.51 | 0.59 to 0.65 |

AUC is the chance that the bad message gets the higher score. 0.5 is a coin toss.

**What it means.**

1. **Insults: yes.** The gain is clear (+0.10, 95% interval +0.07 to +0.13). When 2% of harmless messages are flagged by mistake, the general filter catches 34% of the toxic ones and ours 70 to 74%.
2. **Threats: not clear.** The gain is small and its interval includes zero (+0.06, 95% interval -0.02 to +0.14). At the same 2% of false alarms, the general filter catches 1 of the 40 real threats and ours 2 to 14, depending on the training. Three more filters, trained on the labels from before the authors corrected some, gain slightly more (+0.08, interval just above zero, up to 0.16). With only 20 groups, none of this is firm.
3. **The sentences have a shortcut.** With the ending alone ("at the school" against "at the tower"), our League filters separate the two meanings about as well as with the full sentence. With a harmless verb ("i will meet him at the school") they do only a little worse. So a part of any gain may be "school sounds bad" and not "this is a threat". The final study must include this control.
4. **"You" matters more than meaning.** Changing "him" to "you" moves every filter more than changing game talk to a real threat.

**A sharper question, from the author's idea of comparing the two languages.** Did the filter learn that "kill" has two meanings, or did it only turn the word down? In the practice groups, League training leaves the verb 31% of its push in game sentences and 30% in real threats (difference 2 points, 95% interval from 5 points less to 1 point more). So it turned the word down everywhere, and a real threat loses the same protection. This interval is much narrower than the one in point 2. Code: `pilot/chat/quieter_or_wiser.py`. More in the [second debate](../debates/2026-12-22-language.md).

**What went wrong.** An agent that tested the work found the shortcut in point 3. It also found that my first way of adding up the results punished filters that react to "you", and that seven of the 20 groups are not clear enough, such as "i will wait for you in the car park". The first is now a control, the second is corrected, and the third is reported without those groups in the results file.

**Limits.** The practice sentences were written by the AI assistant and must not be used in the final test. The general filter also has a separate "threat" output. It is no better at telling the two meanings apart (AUC 0.58). At 2% false alarms it catches 36 of the 40 real sentences but also flags 37 of the 40 game ones, so it reacts to the violent verb.

**The author's comment on the sentences.** Players do not write "at the school" or "outside after class". In the 11,737 messages used here, "irl" appears in one and "real life" in three, and no message threatens to go to someone's house. Ten pairs that sound more like chat were scored: the League filter flags none of the 10 real threats, not even "i know where you live im coming to kill you", and the general filter flags 7 of them but also 8 of the 10 game sentences (`results/pilot/chat/example_pairs.json`). [How to write the pairs](../writing-pairs.md) has the examples and the rules.

**Originality.** [Guragain et al. (2026)](https://arxiv.org/abs/2607.20447) give the contrast "kill that Tiger" against "kill yourself" in World of Tanks, without testing it. The pair method comes from [HateCheck (2021)](https://arxiv.org/abs/2012.15606) and [contrast sets (2020)](https://arxiv.org/abs/2004.02709).

**Closest work, found on 22 December after this page was first written.** A public [student project](https://github.com/trevoen/machine-learning-interpretability) (pushed on 6 December 2026) uses the same League data and the same filter before and after training. It measures the filters with whole matches kept apart, explains each word with Shapley values, and tests 30 sentences written by hand. For example, "i will kill him top" goes from 0.89 to 0.00 and "kill yourself" from 0.91 to 0.05. So part of this idea is no longer new. Not found there: real-life threats with the same verb as the game sentence, the balance of "him" and "you", the control with a harmless verb, and the sentence test repeated over several trainings. It must be cited.

**For the grade.** Strong: a clear harm on both sides, your own knowledge of the game, one factor (the training), a design with a real control. Weak: if the interval stays wide, the answer is "we cannot tell".

## Plan

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Proposal: "A filter that learned League insults: did it also learn threats?" Mention idea 5 as your second option. | `topic-proposal`, then `rubric-reviewer` in proposal mode | text in the sheet |
| 2 | 23 to 28 Dec | **By hand:** write 60 groups like the example, about 12 a day. Rules: same verb in all four, same "him" and "you", similar length, clearly a threat in real life, clearly harmless in the game, many different endings. The easier way: 40 pairs in `data/chat/to_write.csv`, following [this guide](../writing-pairs.md), and the computer makes the "him" and "you" versions. | none, this is your expertise | 240 sentences, never shown to a filter |
| 3 | 26 Dec | Write the experiment plan: one main number, the prediction and what would prove it wrong. Nothing changes after this. | `controlled-experiment` | `docs/experiment-plan.md` |
| 4 | 28 Dec | Create the control: the same endings with a harmless verb. | `controlled-experiment` | 240 more sentences |
| 5 | 29 Dec | **By hand:** a second League player labels the 240 sentences without seeing yours. Drop the groups where you disagree. | none | agreement in % |
| 6 | 29 to 30 Dec | Train the filter 5 times (about 20 minutes each) and score everything once. | `controlled-experiment` | results files |
| 7 | 30 Dec | Look for leaks, shortcuts and wrong statistics. | `pilot-tester`, `experiment-auditor` | list fixed |
| 8 | 31 Dec | Word contributions for three cases: a correct flag, a wrong flag and a missed threat ([idea 2](2-explain-a-ban.md)). Add your 10 champion pairs ([idea 3](3-teach-the-champions.md)) as a limit. | `controlled-experiment` | one figure, one small table |
| 9 | 31 Dec | **By hand:** read the 20 worst mistakes and say what the filter did not know. | you write, `report-writing` asks the questions | one page in your words |
| 10 | 1 to 3 Jan | Write the 6 pages. | `report-writing`, `rubric-reviewer` in report mode | full draft |
| 11 | 4 Jan | Check every number and reference. Submit by the 5th. | `experiment-auditor`, `plan-checker` | clean run from an empty folder |

With 60 groups the interval should be about ±0.05. If the real gain is smaller than that, the study cannot see it, and you must say so.

**Decide on 24 December.** Go on only if a second player has said yes to step 5 and you have at least 12 groups. If not, move to [idea 5](5-referees-mistakes.md), which is already tested. After the 24th it is too late to start idea 6.
