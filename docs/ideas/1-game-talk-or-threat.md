# Idea 1: game talk or real threat?

**In short:** your idea, and still a strong one. Tonight a League filter was trained again without the flaws of the published one. It clearly learns insults. Whether it learns threats is still open, and tonight's tests show exactly how your sentences must be written to find out. It needs work by hand: 40 pairs of messages and a second player to label them. **On 22 December the author chose this idea, with a sharper question. It is in the [experiment plan](../experiment-plan.md).**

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

**Closest work, found on 22 December after this page was first written.** A public [student project](https://github.com/trevoen/machine-learning-interpretability) (pushed on 6 December 2026) uses the same League data and the same filter before and after training. It measures the filters with whole matches kept apart, explains each word with Shapley values, and tests 30 sentences written by hand. For example, "i will kill him top" goes from 0.89 to 0.00 and "kill yourself" from 0.91 to 0.05. So part of this idea is no longer new. It also swaps champions' names, and it notices that "kill yourself" is forgotten after training. Not found there: different amounts of training data, real-life threats with the same verb as the game sentence, the balance of "him" and "you", the control with a harmless verb, and the sentence test repeated over several trainings. It must be cited.

**Originality of the chosen question** (an agent, 12 searches, 22 December). Partly done. No study was found that changes the amount of game chat and measures whether a violent word keeps its weight in real threats. The parts exist:

- The public project above already writes that Toxic-BERT "forgot" the case where "kill" is a threat. That is one sentence ("kill yourself", 0.05), in one of its four trained models. So it is a lead and not a proven result.
- [ToxBuster (2023)](https://arxiv.org/abs/2310.18330) shows a curve of game toxicity by number of training messages. Only overall scores, nothing on threats or on words.
- [Chen et al. (2022)](https://arxiv.org/abs/2204.08039) explain a language model with sampling Shapley and compare the explanations as the training data grows (from 0 to 1% of the data), in other tasks. The closest method, to be cited.
- [Checking HateCheck (2022)](https://arxiv.org/abs/2204.04042) shows that extra training can make a hate-speech filter forget what it knew.

**What the League data can teach.** In the 7,981 training messages, "kill" appears in 112 and only 7 of those are toxic. "kill yourself" and "kys" never appear (`results/pilot/chat/violent_words.json`, code in `pilot/chat/violent_words.py`). So the filter sees almost no real threats. The honest question is whether what it already knew about threats survives.

**For the grade.** Strong: a clear harm on both sides, your own knowledge of the game, one factor (the training), a design with a real control. Weak: if the interval stays wide, the answer is "we cannot tell".

## Plan

**The calendar, the rules and the instructions for the night are in the [experiment plan](../experiment-plan.md),** rewritten on 28 December. This page keeps the tests that led to it.

The question the author chose: **with more League chat, does the filter learn that "kill" has two meanings, or does it only stop reacting to the word?** The text for the instructor is in [proposal.md](../proposal.md).

### Rehearsal of 23 December

One training per size, on the 80 practice sentences written by the assistant. It tests the code and the plan. It is not evidence for the report. Numbers: `results/pilot/chat/amount.json`.

| League messages | Finds toxic League messages (AUC) | Scores a threat above game talk (AUC) | Change in the threat number, with interval | Threats flagged at the usual line, of 40 | Threats flagged at 5% false alarms | Game talk flagged at 5% false alarms |
|---|---|---|---|---|---|---|
| 0 | 0.864 | 0.593 | | 31 | 27 | 27 |
| 125 | 0.884 | 0.590 | -0.003 (-0.060 to +0.065) | 25 | 27 | 23 |
| 250 | 0.904 | 0.615 | +0.022 (-0.040 to +0.088) | 13 | 26 | 23 |
| 500 | 0.911 | 0.586 | -0.006 (-0.063 to +0.065) | 6 | 24 | 17 |
| 1,000 | 0.915 | 0.594 | +0.001 (-0.075 to +0.074) | 1 | 12 | 7 |
| 2,000 | 0.927 | 0.613 | +0.020 (-0.085 to +0.110) | 2 | 13 | 9 |
| 7,981 | 0.938 | 0.633 | +0.040 (-0.019 to +0.113) | 1 | 21 | 10 |

The interval is wider than the usual 95%, because "at some size" gives the result six chances.

- **The language of the game:** better at every size.
- **Real threats against game talk:** no clear change at any size. The largest is with all the messages, but one training cannot separate it from chance. The interval covers other sentences like these, not the luck of a training.
- **The clearest harm:** at the usual line, the filter goes from flagging 31 of 40 threats to 1. At 5% false alarms with all the messages, game talk falls more than threats. That could be the start of a sweet spot, but it is not clear, because the line comes from only 15 matches.

How much weight each part keeps after training:

| League messages | Violent verb, game talk | Violent verb, real threat | Other words, game talk | Other words, real threat | A plain insult |
|---|---|---|---|---|---|
| 125 | 115% | 115% | 96% | 101% | 125% |
| 250 | 80% | 81% | 80% | 87% | 123% |
| 500 | 69% | 71% | 60% | 66% | 152% |
| 1,000 | 62% | 62% | 56% | 60% | 128% |
| 2,000 | 53% | 51% | 78% | 82% | 114% |
| 7,981 | 34% | 35% | 40% | 44% | 88% |

The verb keeps almost the same share in game talk and in real threats at every size (at most 2 points apart). The other words also get quieter, so the verb alone does not explain it. Plain insults gain weight up to 2,000 messages and lose some with all of them.

**Time.** The trainings took 8 to 10 minutes each, at night with the computer free, so the 30 of the study need about 5 hours.

**Extra check, only if there is time:** the same 80 messages through five other ready-made toxicity filters, without training. It shows whether the problem before training is only in Toxic-BERT. They are listed in [sources.md](../sources.md).

**Left for the discussion, not for the experiment:** can a player contest a ban when shown the words ([idea 2](2-explain-a-ban.md)), and threats hidden behind champion abilities ([idea 3](3-teach-the-champions.md)).
