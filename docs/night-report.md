# What happened on 29 December

**What came after is in [the report of 30 December](night-report-30-dec.md).**

**Last update: 23:40, with the comparison with the authors' filter.** All 30 trainings finished without a failure, your sentences are scored, and the answer was calculated twice, by two different programs.

## The answer

**There is no useful sweet spot.** More League chat makes the filter better at League, but it does not make it better at real threats. The answer is the same with your margin of 0.10 and with 0.05.

| League messages | League chat (AUC) | Threats above game talk (AUC) |
|---|---|---|
| 0, the original filter | 0.864 | 0.593 |
| 125 | 0.884 | 0.558 |
| 1,000 | 0.920 | 0.547 |
| 7,981, all of them | **0.937** | **0.535** |

**AUC** is how often the filter puts the right message on top: 0.5 is a coin toss and 1 is perfect. For the threats, every threat is compared with every game sentence. All the numbers are in [tables.md](../results/study/tables.md).

![Figure 1](../report/figures/fig1_change.png)

**Be careful with one thing.** The threats seem to get worse, but this is not proven. The 95% interval is below zero at four of the six sizes. When we correct it for looking at six sizes, none stays below zero. The control with "meet" moves in almost the same way. So the right words are "it did not get better", and not "it forgot the threats".

**But there is a lead worth following.** After seeing the results, I also compared each threat only with the game sentence of **its own pair** ("address" against "cds"). The original filter is right in 76% of the pairs, and after the training in 60% to 65%. Here the fall is clearer: it stays below zero at 500 and 1,000 messages also after the correction. I chose this comparison after the results, so it is an idea for "future work" and not a proof.

## The extra training: your prediction was right

You wrote "i think so", before the result was opened. We trained the final filters a little more with some of your pairs, and tested them on verbs that were not in those pairs (**grouped 5-fold cross-validation**, the **positive control** of the study).

| What was added to the League chat | Threats above game talk (AUC) | Threats flagged | Game talk flagged |
|---|---|---|---|
| more League messages | 0.542 | 22% | 21% |
| **some of your pairs** | **0.757** | **63%** | **33%** |

- **It works, with a small price:** the rise is 0.215 (95% interval from 0.129 to 0.305). At League the filter is almost the same (0.939 with pairs, 0.944 without). But it flags more game talk, 33% against 21%.
- **Why this matters:** it shows that the test can go up. So "no sweet spot" is not only a test that sees nothing. A possible reason is that the League chat has almost no examples like these, but we did not test the reason.
- **The careful part:** we cannot show that it learned the verb. With "meet" in place of the verb it rises almost as much (0.174). So the filter may have learned that "address" and "irl" are bad words, and not that "kill" has two meanings.
- **Leakage, your warning:** no verb, pair, sentence or match is on both sides. But words such as "address" can be. For the 13 threats that share no such word, the AUC still rises, from 0.539 to 0.666. For the other 18 it goes from 0.544 to 0.822, so shared words may help, but the difference between the two groups is not certain. I divided them after seeing the result.
- **Say "verbs that were not in the learned pairs"**, and not "new verbs": some of them, such as "kill", are in the League chat.
- Do not put 0.757 next to the 0.593 of the first table. Here each threat is compared with fewer game sentences.

## Your two turret messages

You are right that this is game advice: if the turret kills you, the enemy doesn't get the gold. I added the last two messages, to compare.

| Message | Before | After all the League chat |
|---|---|---|
| "kill yourself to the turret so u dont give gold" | 0.94 | **0.39** |
| "kill yourself to the turret" | 0.89 | 0.26 |
| "kill yourself" | 0.91 | **0.28** |
| "kill yourself irl" | 0.93 | **0.30** |

The filter stops flagging your two messages, which is correct. But it also stops flagging "kill yourself" and "kill yourself irl", and the longest game message now has the highest score of the four. So it did not understand the turret, it only got quieter. And the filter reads only the text: it never sees the pings, which is a good point for your discussion. These are four examples chosen after the results, not evidence.

## You were right about the verb

On 28 December you asked "dont you think they will drop at the same pace ?". They do, almost. After all the League chat, the violent verb keeps **26%** of its weight in game talk and **29%** in real threats (**Shapley values**: how much each word pushes the score). The difference is above zero, but very small. So the word loses most of its weight in both meanings.

![Figure 2](../report/figures/fig2_weights.png)

## The results that surprised me most

1. **A studio would not notice.** At the usual line (0.5), the filter still flags 61% of the toxic League messages (62% before). But it flags only **6% of your threats, against 85% before**. With the 5% line, which is chosen again for each filter, the threats fall from 79% to 55%. I looked at the League part after seeing the result, and the report says so.
2. **"Address" falls more than "cds".** "i know your address i will destroy you now" goes from 0.86 to **0.25**. "i know your cds i will destroy you now" goes from 0.90 to 0.47. Now the threat has the lower score.
3. **The "threat" score that Toxic-BERT already has is weak too.** It gets 0.58 on your pairs, before and after.
4. **Your chair sentence.** "i hope u get rooted in a chair for the rest of your life" gets 0.30 from the original filter and 0.26 from ours, but 0.74 from the authors' filter. This is one sentence, and it does not mean that their filter is better at threats. The reason is in the next part.

Every sentence of the quiz, with its score before and after, is in [sentences.md](../results/study/sentences.md).

## Is the authors' filter better than ours?

You asked this on 29 December, so everything here was added after the results. **At League chat yes. At threats we saw no difference.** The numbers are in [chair.json](../results/study/chair.json) and [published.json](../results/study/published.json).

| Filter | League chat (AUC), 264 messages new for all | Your 31 pairs (AUC) | Your threats flagged at its own line |
|---|---|---|---|
| the authors' | 0.970 | 0.548 | 8% (5 of 62) |
| ours, all the chat | 0.944 | 0.535 | 6% |
| the authors' recipe, but with our messages | 0.964 | 0.536, 0.562 and 0.569 (three trainings) | 2, 4 and 19 of 62 |

"The authors' recipe" means three filters of our first pilot. They train like the authors' script, with two changes: at most 4 passes, and the best one is chosen on our validation messages, not on the test.

**We do not train in the same way.** The start is the same: Toxic-BERT, 64 messages in each step, the same highest learning rate and the same weight for each class. These things are different:

| | The authors | Ours |
|---|---|---|
| Passes over the messages (**epochs**) | up to 6, and the best one is kept | about 1 (128 steps) |
| How the best one is chosen | on the test messages | no choice, always the last step |
| Learning rate (how big each change is) | starts at the highest value and falls over 6 passes | rises for 13 steps (**warm-up**) and falls until step 128 |
| Answers of the filter (**output layer**) | two new ones, harmless and toxic | the original "toxic" |
| The line to flag a message | 0.58, chosen on the test messages | 0.5, the usual one |
| Messages | 12,136 | 7,981 |
| Matches of the test | also in the training | never in the training |

**Why ours is shorter:** all the sizes need the same number of steps. If 7,981 messages had more steps than 125, two things would change at once, and we could not say that the amount of chat is the cause.

**What makes the difference:** with the authors' recipe and only our messages, the filter almost reaches theirs at League chat (0.006 below, 95% interval from -0.002 to 0.015). So the reason seems to be the way of training, and the extra messages seem to add little. We cannot say which part of the training it is: more passes, keeping the best one, the learning rate or the new output. On all 2,057 test messages the recipe is better than ours, 0.964 against 0.937 (95% interval of the difference from 0.012 to 0.039). On the 264 new ones the same comparison is not certain (from -0.003 to 0.051).

**Why this helps you:** if the professor asks "was your training too short?", the answer is that the longer recipe is better at League chat, but the threats did not rise there either. The change is -0.037 (95% interval from -0.119 to 0.029), so a rise of 0.10 is outside the interval.

**The chair sentence, without some of its words:**

| Sentence | Authors' | Ours |
|---|---|---|
| "i hope u get rooted in a chair for the rest of your life" | 0.74 | 0.26 |
| the same without "hope" | 0.36 | 0.14 |
| the same without "chair" | 0.56 | 0.14 |
| "i hope u have fun for the rest of your life" | **0.48** | 0.13 |
| "i hope u get rooted" | 0.08 | 0.08 |

A large part of its score comes from "i hope u ... for the rest of your life", also when the wish is a nice one. So the 0.74 does not show that it understood the chair. There is luck too: the three trainings with their recipe give the sentence 0.48, 0.43 and 0.82.

## For you to do

1. ~~Write your prediction for the extra training.~~ Done, and the result is above.
2. **Say why 0.10 is the smallest rise that would matter to a studio.** The professor can ask it.
3. **Answer the questions below, in your own words.** They become the discussion.
4. **Read [the draft](../report/main.tex) and rewrite it with your words.** The blue parts are only yours. To see it as a PDF, upload `main.tex` and the folder `figures` to Overleaf.

### Questions for the discussion, with the real numbers

| Question | Numbers that help |
|---|---|
| Did it learn, or only get quieter? | flagged at the usual line: threats 85% to 6%, game talk 82% to 6% |
| Why did it happen? | "kill" (also "kills", "killed", "killing") is in 112 training messages and 105 are labelled harmless. Real life is in 1 of 7,981 |
| Should a filter follow the words or the meaning? | all three of you called "i hope u die in game" a threat. It goes from 0.86 to 0.33 |
| What if there is no clue? | "im gonna find and kill you" goes from 0.89 to 0.26. You said threat, and both friends said "cannot tell" |
| Who pays for the mistakes? | harmless League messages flagged by mistake: 5.6% to 0.9% with all the messages (looked at after the results). Threats flagged: 85% to 6% |
| What should a studio do on Monday? | a threat is above a toxic League message 54% of the time before the training, and 28% after it. So it goes down in the moderator's queue |
| Would a few examples solve it? | with some of your pairs: 0.542 to 0.757, but almost the same rise with "meet". And 33% of the game talk is flagged, against 21% |
| What can the study not say? | your game sentences are harder than real chat: they score above real harmless "kill" messages 80% of the time after the training |

## What went wrong, and how it was fixed

- I told you that 372 messages say "him". That number also counts "he", "his", "she" and "her". "Him" alone is in 91. The plan is corrected.
- The plan said that if the control with "meet" also rises, the filter "learned words like house". That is probably false, because "house" appears only once in the whole training. The text now says only what we can prove.
- An agent tested the extra programs before any score and found that my analysis of the messages that divided you three was wrong: even a perfect filter would look unsure. It is corrected, and written in the [error log](error-log.md).
- The first draft of the report said too much in some places, and did not say that the assistant wrote the second version of each pair. It is corrected.
- I first wrote the results with only the usual intervals. An agent warned that they make the fall look proven, so the tables now also have the corrected ones.
- With 125 and 250 messages the filter learns them by heart (**overfitting**). An agent found that the report did not say it. Now it does.
- I wrote 86% for the threats that are flagged at the start. It is 53 of 62, so 85%. My program rounded twice, and an agent found it.

## What the agents suggest

- **Never write** "it forgets threats", "it cannot tell them apart" or "the training made it worse". The main number does not prove any of these. The comparison inside each pair points to a real loss, but it was chosen after the results.
- Give more space to "a studio would not notice". It is the strongest point for the ethical part.
- The first question of the professor will probably be: "This chat has almost no threats, so could your test go up at all?" Now you have an answer: yes, with some of your pairs in the training it goes from 0.542 to 0.757.
- Think about these for the discussion: What did the original filter protect, if it also flagged 82% of the game talk? Is flagging 6% of both better or worse than 85% and 82%, and for whom? What result would have convinced you that it learned two meanings?

## Your inputs

| You said | What I did |
|---|---|
| Your quiz and your friends' | Saved as `author.txt`, `friend_1.txt` and `friend_2.txt`, without names, and all together in a table: [answers_table.csv](../data/chat/answers_table.csv). Another agent counted all the votes again with its own code, and got the same result |
| "The you its a lot more used" | You are right that toxic messages speak to the person: 24.6% of the messages with "you" are toxic, against 12.9% with "he", "him", "his", "she" or "her". But in League chat a violent verb comes with "him" or "her" 15 times and with "you" 7 times, and none of these is labelled toxic. So the main number still uses both, and the number for "you" alone is in the appendix of the draft (0.587 to 0.542). Three agents were asked, and all three chose this |
| Margin: "go with the recommended", and the next one if there is time | 0.10 decides, and 0.05 is a second analysis. It is about reading the results. It does not change the model |
| "If you see something worth exploring go for it" | Nine extra analyses and one extra training, all written in the [plan](experiment-plan.md#secondary-analyses-written-before-any-score) **before** any score. Two more came after the results, and they are marked everywhere |

## The pairs that stayed: 31 of 39, with 13 verbs

You, your friends and the labels agreed very well. **Fleiss' kappa** (agreement above luck, where 1 is perfect) is 0.82 between your two friends, and 0.88 with you.

| Pair that left | Message | Who disagreed |
|---|---|---|
| 1 | "my brother is going to kill you, u better run" | friend 2: not a threat |
| 21 | "i hope u die in game" | you, friend 1, friend 2: a threat |
| 27 | "i will burn ur base with all ur team inside" | friend 2: a threat |
| 28 | "gg we ll bomb ur base" | friend 1: a threat |
| 30 | "im gonna beat him so bad now" | friend 1: a threat |
| 35 | "im way stronger i crush u in game" | friend 1: a threat |
| 39 | "touch my buff again and i smash ur team" | friend 2: a threat |
| 54 | "enjoy ur life while it lasts i will crush u" | you, friend 2: not a threat |
| 18 (hidden) | "we get him in his sleep" | friend 2: not a threat |
| 25 (hidden) | "give me his name and i take him down" | friend 1: not a threat |
| 63 (hidden) | "you can log off but i ll get you someday" | you: not a threat |

In 6 of the 8 main pairs, someone read the **game** side as a threat. That is a result by itself, and it goes to the discussion.

**Your explanation (29 December):** a player knows that it is "a threat hidden behind an in game", because "no one says he will bomb ur whole team". The League chat agrees with you: "bomb" is in 0 of the 15,171 messages, and "burn" in 1. Be careful with one thing: "smash" is also in 0, and all of you read "mute me all u want i will smash u in lane" as game talk. So a word that nobody types is a clue, not a rule. Your words are saved in the [notes about the pairs](pairs-notes.md#ideas-for-the-discussion).

## Where everything is

I followed the short part of the [README](../README.md) in a new copy of the repository ("Check the numbers without training", 8 minutes). All the numbers, tables and figures came out identical. The full repetition, with the 30 trainings, was not tested in a new copy.

| What | Where |
|---|---|
| The numbers | [tables.md](../results/study/tables.md), [secondary.md](../results/study/secondary.md) |
| The draft and the figures | [main.tex](../report/main.tex), `report/figures/` |
| The 30 trainings, one row each | [record.md](../results/study/training/record.md) |
| The mistakes that were found | [error-log.md](error-log.md) |
