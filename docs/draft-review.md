# Review of the draft: grade, flaws and how to correct them

30 December 2026, evening. The draft is [main.tex](../report/main.tex). Five readings by agents that did not write it: two graded it as the professor would, one read it for the first time, and one compared the numbers with `results/`, before and after the corrections. The grades are guesses, not the professor's.

## Is the draft good enough?

**The experiment is. The text is not yet, and the missing part is yours.** The draft of this afternoon was worth about 15 of 20. The corrected one is worth 14.5 to 17 if you only remove the colours, and 16.5 to 19 if you rewrite the discussion well.

| Criterion | This afternoon | Corrected draft | If you rewrite it well | What holds it back |
|---|---|---|---|---|
| Creativity (3) | 2.3 to 2.7 | 2.5 to 2.9 | 2.6 to 3.0 | little |
| Experiments (7) | 5.3 to 6.0 | 5.6 to 6.3 | 6.0 to 6.7 | the sentences are invented |
| **Reflections (7)** | 4.5 to 5.3 | 4.4 to 5.3 | **5.6 to 6.5** | **the opinions are not yours yet** |
| Clarity (2) | 1.0 to 1.3 | 1.2 to 1.5 | 1.5 to 1.9 | many numbers in the results |
| Bibliography (1) | 0.7 to 0.8 | 0.8 to 0.95 | 0.9 to 1.0 | little |

The second grade was given before the last corrections, so some of its flaws are already solved.

The answer of the study did not change: **no useful sweet spot**. The auditor recalculated it in several ways, and it holds in all of them.

## What only you can do

This is worth more points than everything else together.

### 1. Answer four questions in your own words

Two or three sentences for each, in English or Portuguese. I put them in the report.

| Question | A result that helps you |
|---|---|
| **When does a missed threat matter more than an unfair ban?** You said that the unfair ban is worse. Is it still true for "i know your address"? | If 5% of the harmless messages may be flagged, the trained filter loses threats (79% to 55%). With a very strict filter (1%) we see no certain loss |
| **Why did the filter not learn the second meaning?** | "Lane" had to become a sign of game talk. The opposite happened: it lowered the score by 0.49 before, and by 0.05 after. And "kill means harmless" is right in 105 of 112 training messages |
| **What should happen when there is no clue?** "im gonna find and kill you" | You called it a threat, both friends could not tell, and the score fell from 0.89 to 0.26 |
| **Would you use this filter in League? For what?** | 34% of the players without any toxic message got a flag before, and 8% after. But a threat scores above a toxic message only 28% of the time (54% before), so a moderator would reach it later |

Your [notes about the pairs](pairs-notes.md#ideas-for-the-discussion) have more good material that the report does not use: "is a bluff still a threat?" and "toxic is not the same as a threat".

### 2. Confirm or change these sentences

| Colour | Where | Sentence |
|---|---|---|
| blue | results | "I did not expect this to be better at threats." |
| purple | introduction | "I play League, so both sides matter to me..." |
| purple | rules | why a rise smaller than 0.10 is not useful for you |
| purple | discussion | all of them: they are my suggestions, not your opinions |
| purple | acknowledgements | "I then rewrote the text and I am responsible for all of it." Only true after you do it |
| purple | acknowledgements | your friends knew that some messages are violent, and could stop at any time. Is this true? |

**Do not only remove the colours.** Then the report would say that you think things that you never said.

### 3. Be ready for these questions

| The professor may ask | Short answer |
|---|---|
| League chat has almost no threats. Was the result not obvious? | The filter already knew some threats from Wikipedia. We did not know if that would survive, or if the usual test would show the loss. It does not show it |
| Did it lose the threats, or is it only stricter? | Both. At the usual threshold a big part of the fall is strictness. With the same 5% of wrong flags for every filter, it still finds fewer threats |
| Why 0.10? | We chose it before the results, and it decided nothing: any margin above 0.005 gives the same answer |
| Did the pairs teach the meaning? | We cannot show it. The gain is mostly in threats that share a word, such as "address", with the learned pairs |
| Do invented sentences count? | Only for sentences like ours. It is the first limit in the report |

## What was wrong, and what I did

All of this is already in the draft.

| Flaw | Why it matters | Correction |
|---|---|---|
| "85% of the threats before, 6% after" was the headline | it compares a loose filter with a strict one, and a big part of the fall is only that | the headline is now the fair comparison, with the same 5% of wrong flags: 79% to 55% |
| "With some pairs, the filter gets better at both" | the rise is 0.209 for the 18 threats that share a word with the learned pairs, and only 0.049, not certain, for the other 13 | it is in the abstract, the results and the conclusion |
| "25 pairs did what thousands of messages did not" | we never trained with pairs alone, only with all the chat and pairs together | changed, and the text says it |
| the test with pairs was not compared with the original filter | it is the comparison that a studio needs | calculated: 0.615 before, 0.757 with all the chat and pairs |
| "We see no sign" of a second meaning | one measure of the plan gives a weak sign | "We cannot show it", and the sign is in the appendix |
| the margin looked chosen to win | the professor will ask | the text says that it decided nothing, and that we had seen the pilot |
| my first picture of the words used the pair "cds / address" | it is the worst case of the 31 pairs | now it is a typical pair, "my adc is fed / my cousin is armed" |
| insults against threats were almost not there | the professor suggested this comparison | all 12 insults are flagged by all 30 filters. It is only an example, because they are easy |
| no result with real "kill" messages at the usual threshold | invented sentences are our weak point | of 22 real harmless ones, the original filter flags 13 and the trained ones none |
| "Only the seed is different" between two filters | the seed also chooses the messages, and one filter flags almost everything violent | corrected |
| some planned results were missing | leaving them out looks like choosing | they are back, most of them in the appendix |
| 11 long paragraphs of results, and terms made by us ("line", "main number") | the hardest part to read | fewer paragraphs, usual terms (threshold, AUC), and one mark (†) for what was added after the results |
| only two figures | the reader could not see the study | six figures (below) |
| the question had changed from "stop reacting" to "react less" | it looked adapted to the result | the original words are back |

**Not corrected:** some paragraphs of the results still have many numbers, and there is no test with real threats. Pairs made from real messages, or by another writer, would help, but the reviewers advise against new experiments now.

## The figures

| Figure | What it shows in five seconds |
|---|---|
| 1, `how` | the study: one filter, more and more chat, two tests |
| 2, `main` | League chat goes up, threats do not. With the same wrong flags: more toxic messages, fewer threats |
| 3, `dots` | every sentence: threats and game talk fall together, and separate a little with the pairs |
| 4, `words` | one pair: "destroy" loses its weight on both sides |
| 5, `fig2_weights` (appendix) | the verbs lose weight, the insults much less |
| 6, `choice` (appendix) | wrong flags against threats found, for every filter |

They are made by programs from the results (1 to 4 and 6 by [figures.py](../pilot/chat/figures.py), 5 by [study_output.py](../pilot/chat/study_output.py)). They also work in black and white.

## LaTeX

No other chat had installed it, so I installed [Tectonic](https://github.com/tectonic-typesetting/tectonic). To make the PDF, open a terminal in `report/` and run `tectonic main.tex`. The draft compiles with no missing reference: 6 pages with the references, and then the appendix, which does not count for the limit.

## Later, as you asked

- **Fri 1 Jan:** clean the repository, and write a notebook so that the professor can train the filters herself.
- **Sun 3 Jan:** try the notebook from an empty folder.
- **Before it is public:** old versions of the repository describe proposals of other students. So the public copy starts without the old history, or you send a .zip on Moodle, which the rules also accept.
