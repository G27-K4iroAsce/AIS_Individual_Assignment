# What happened on 29 December

**This file is updated during the work. Last update: 05:15. The results are not here yet.**

## Your inputs

| You said | What I did |
|---|---|
| Your quiz and your friends' | Saved as `author.txt`, `friend_1.txt` and `friend_2.txt`, without names, and all together in a table: [answers_table.csv](../data/chat/answers_table.csv). Another agent counted all the votes again with its own code, and got the same result |
| "The you its a lot more used" | You are right that toxic messages speak to the person: 24.6% of the messages with "you" are toxic, against 12.9% with "he", "him", "his", "she" or "her". But "kill him" is more common than "kill you", and it is game talk. So the main number still uses both, and the number for "you" alone goes next to it. Three agents were asked, and all three chose this |
| Margin: "go with the recommended", and the next one if there is time | 0.10 decides, and 0.05 is a second analysis. It is about reading the results. It does not change the model |
| "If you see something worth exploring go for it" | Nine extra analyses and one extra training, all written in the [plan](experiment-plan.md#secondary-analyses-written-before-any-score) **before** any score |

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

## What went wrong, and how it was fixed

- I told you that 372 messages say "him". That number also counts "he", "his", "she" and "her". "Him" alone is in 91. The plan is corrected.
- The plan said that if the control with "meet" also rises, the filter "learned words like house". That is probably false, because "house" appears only once in the whole training. The text now says only what we can prove.

- An agent tested the extra programs before any score and found that my analysis of the messages that divided you three was wrong: even a perfect filter would look unsure. It is corrected, and written in the [error log](error-log.md).
- The first draft of the report said too much in some places, and did not say that the assistant wrote the second version of each pair. It is corrected.

## For you to do

1. **Write your prediction for the extra training before you see its result:** if the filter also learns from your pairs, does it get better at threats it never saw? Write one or two sentences in `data/chat/prediction.txt`. The result is saved, and nobody has opened it.
2. The parts in blue of [report/main.tex](../report/main.tex) are yours: introduction, discussion and conclusion.
