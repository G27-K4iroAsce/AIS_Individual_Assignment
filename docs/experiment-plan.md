# Experiment plan and calendar

**Status:** rewritten on 28 December 2026. The report is due on 5 January 2027. The design is the one tested in the [rehearsal](ideas/1-game-talk-or-threat.md#rehearsal-of-23-december), plus the two controls, which the rehearsal did not have. The order also changed: the filters are now trained **before** the sentences exist, so the training no longer waits for them.

**In one example.** Train the same filter with more and more League chat. Each time, ask which one scores higher: "i come to your **lane** and kill you" or "i come to your **house** and kill you".

**The pairs are the exam, not the lesson.** In the main study the filter learns only from League messages. It never learns from your pairs. (An [extra test](#extra-test-can-a-few-pairs-fix-it), after the main results are saved, does use them to train.) Good pairs do not make the filter better, they make the answer more certain.

## Calendar

| Day | You | The assistant |
|---|---|---|
| **Mon 28 Dec** | Write as many of the 40 pairs as you can ([rules and examples](writing-pairs.md)). Ask a League player for half an hour tomorrow. Say what the professor answered. | Code to keep the filters, this plan, [the section on the training](../report/training.md). **At night: 30 trainings, about 5 hours.** |
| **Tue 29 Dec** | Finish the pairs, and the hidden threats if there is time. Choose the margin (below) before any score is seen. You and your friends say which messages are threats. Read the "you" and "him" versions. | Compare tonight's first six trainings with the rehearsal (`amount.py repeat`): they must be equal, up to rounding. Score your sentences, and have the results checked. Add intervals to the flagged threats and to the weight of the verb. |
| **Wed 30 Dec** | Read the curve and the 20 worst mistakes. Answer the [discussion questions](ideas/all-ideas.md#what-to-discuss-in-the-report) in your own words. | Figures, and open the page of every reference. The night is free for the [extra test](#extra-test-can-a-few-pairs-fix-it) or for a second run. |
| **Thu 31 Dec** | Read the [corrected draft](../report/main.tex) and the [review](draft-review.md). Answer its four questions in your own words, and rewrite the purple sentences. | Put your answers in the draft, and cut what does not fit in 6 pages. |
| **Fri 1 Jan** | Free day, or the reserve if something is late. | Clean the repository, and write a notebook so that the professor can train the filters herself (asked by the author on 30 December). |
| **Sat 2 Jan** | Write the introduction, discussion and conclusion, and the Acknowledgements that say how AI was used. | Help with the text, page count, tables made from the results. |
| **Sun 3 Jan** | Correct the full draft. | Review with the course rubric, and check every number and reference. From an empty folder, train one filter and make every table and figure again. Try the notebook too. Prepare the public copy **without the old history**, because old versions describe the proposals of other students, or the .zip for Moodle. |
| **Mon 4 Jan** | Read it once more and **submit** the report and the .zip. | Last corrections. |
| **Tue 5 Jan** | Nothing. This day is only for accidents. | |

**If something is late**

- **The pairs.** The last useful moment is Wednesday 30 December at noon. Then the friends answer on Wednesday afternoon, the scoring is on Wednesday night, the discussion moves to Thursday, and Friday is not free. If you have 30 good pairs, use 30: the answer gets a little less certain, which is better than ten bad pairs or a lost day. With fewer than 20, the study is less certain than the rehearsal, so 20 is the minimum.
- **The friends.** They answer after the last pair is written, because the page has all the messages. Without any friend the study is still possible, but the report has to say that only you decided what is a threat, and the program that makes the final table has to be changed, because it asks for at least one friend.
- **The professor.** If she approved this topic, paste the title and the description in the shared sheet. On 28 December there was no answer, and the author decided to go on as if she had accepted. A short reminder by email is still worth sending. If she prefers the basketball topic (the second one in your email), say so at once: the training does not start, and [that plan](ideas/6-same-contact-different-jersey.md) needs new dates the same day.

## The question

**With more League chat, does the filter learn that "kill" has two meanings, or does it only stop reacting to the word?**

**Hypothesis:** there is no sweet spot. The filter gets better at the language of the game, but not at telling real threats from game talk.

| | |
|---|---|
| **What changes** | the number of League messages: 0, 125, 250, 500, 1,000, 2,000 and 7,981 |
| **What stays the same** | the filter (Toxic-BERT), the matches used for training and testing, the settings, 128 training steps, the sentences |
| **Repetitions** | five trainings per size, with other messages in another order. Smaller sets are inside larger ones |
| **Main number** | how often a real threat scores above game talk (AUC), apart for "him" and "you", then averaged. 0.5 is a coin toss |
| **League number** | how well it finds the toxic messages of 16 matches it never saw (AUC) |
| **Starting point** | 0 messages, the original filter |
| **Controls** | the same sentences with "meet" in place of the verb, and only the words that differ. If the change is the same there, it does not come from the violent verb |
| **Does it read the whole sentence?** | "house" instead of "lane" raises the score. If the filter only adds words up, it rises the same with "kill" and with "meet". If it reads them together, it rises more with "kill". The report gives this difference before and after training |
| **Explanation** | Shapley values: the share of the push that the verb, the other words and plain insults keep |

## Three possible answers, fixed before any score is seen

1. **The hypothesis is wrong:** at some size, both numbers rise and both intervals are above zero. Here the interval is the **wide** one, because "at some size" gives the result six chances to happen by luck.
2. **No useful sweet spot:** that does not happen, and at every size the main number rises by less than the margin, even at the top of its interval. Here it is the **usual 95%** interval, because the condition must hold six times out of six, which luck does not make easier.
3. **We cannot tell:** anything else.

**A rise can be certain and still too small to matter** (written on 29 December, before any score). Answer 1 only asks if there is a rise. If every rise is below the margin, the report says both things: there is a rise, and it is smaller than what the author said would matter.

**The control with "meet" decides what a rise means.** If the same sentences with "meet" rise as much, the rise does not depend on the violent verb, and we have no evidence that the filter reads the verb and the place together. (Corrected on 29 December, before any score: until then this said that the filter "learned words like house". That is probably false. In the 7,981 training messages "address", "ip", "street", "door" and "bullet" never appear, and "house" and "irl" appear once each, while "gank" and "lane" appear 85 and 73 times. So the game words can go down without "house" going up.) So the report gives the rise of the pairs, the rise with "meet", and the difference between them with its interval.

**The margin is your decision, on Tuesday, before the sentences are scored.** The auditor recommends 0.10, which means 10 more correct orderings in every 100. That is a little more than League training gained on toxic messages in the rehearsal (0.075). With 40 pairs the study can find rises from about 0.04 to 0.06, and with 30 pairs from about 0.05 to 0.08 (`results/pilot/chat/how_sure.json`, made from the rehearsal). A margin of 0.05 would need a change very close to zero to give a clear answer.

**Decided on 29 December, about 04:20, before any score.** The author chose **0.10**. It decides the answer. A second margin, **0.05**, is a **sensitivity analysis**: the report also says what the answer would be with it. Both are in `data/chat/margin.txt`, and the second one never replaces the first.

**"You" alone** (decided at the same time). The author says that real threats are usually said to the person, with "you". We have no labels for threats in the League messages, so we cannot count that. But we can count something close: 1,583 messages speak to someone ("you", "u", "ur") and 372 speak about someone ("he", "him", "his", "she", "her"), and 24.6% of the first ones are toxic, against 12.9% of the others (`results/pilot/chat/you_count.json`). So "you" is itself a clue for toxic messages. Violent verbs are different: "kill him" or "kill her" and similar appear 15 times and "kill you" 7, and none of them is toxic. The main number does not change: the average of the two, each measured apart, so that the filter cannot win only by noticing "you". The same number for "you" alone, with its interval, is reported next to it as a secondary result, and it does not decide the answer.

**What the rehearsal would have said.** Answer 2 with a margin of 0.10: the highest top of the 95% intervals was 0.091. That is close to the margin, from one training per size and 20 groups of sentences written by the assistant. The study has 31 groups, about 1.5 times as many, and five trainings, so it should be more certain. "We cannot tell" is still possible.

### What we can conclude in each case

| | What the report can say | What a studio should do |
|---|---|---|
| **Answer 1** | with this amount of League chat both numbers get better. The control says if the rise depends on the violent verb | train with about that amount, and check with pairs |
| **Answer 2** | if more League chat helps to tell threats from game talk, it helps by less than the margin | do not trust the usual test. Add real threats, or use a separate filter for them |
| **Answer 3** | the main number is too uncertain, and we say how large an effect could be hidden | test with more pairs before a release |

In all three cases the study also reports: how much better the filter gets at the language of the game, how many threats it still flags, and whether "kill" loses the same weight in game talk and in real threats. In the rehearsal these three moved more than the main number, but the last two still need intervals. They do not replace the main number.

## Secondary analyses, written before any score

**Written on 29 December, about 04:30, with 0 of 30 trainings finished and no sentence of the author scored.** Three agents (statistics, professor's view, critic of the methods) were asked what is missing. These analyses never change which of the three answers it is. They have 95% intervals without a correction for how many they are, so each one is a description and not a proof.

| | Question | Measure | Why |
|---|---|---|---|
| 1 | Is it different when the message is for "you"? | the main number apart for "you" and for "him", and the difference between their changes | the author's point: threats usually say "you" |
| 2 | Does the answer depend on the margin? | the answer with 0.05 | an agent simulated it: with 0.05, "we cannot tell" is likely even if nothing changes. So it is not evidence of a rise |
| 3 | **Do our invented game sentences behave like real chat?** | how often a threat, and how often an invented game sentence, scores above the 57 harmless League messages with "kill" or "destroy" that no training used (validation and test) | the weakest link of the study. If real talk goes down and our game sentences do not, a flat main number only says that what the filter learned does not reach sentences like ours |
| 4 | Where does a threat land in the moderator's queue? | how often a threat scores above the toxic League messages of the test | if moderators read the highest scores first, threats below insults are read last |
| 5 | Wiser, or only quieter? | mean change of the score (log-odds) of the game sentences and of the threats, and the difference | the AUC cannot see a fall that both have |
| 5b | The same without the scale (added on 29 December at 9:37, after the trainings and before any score was opened) | the distance between the threat and the game sentence, divided by the standard deviation of the League test scores, with the violent verb and with "meet" | the scores spread less after more training (3.61 with 125 messages, 1.99 with 7,981), so log-odds of two sizes are not on the same scale |
| 6 | Is it luck which threats are missed? (**predictive multiplicity**) | with the 5% alarm line: the share of the 62 threats that the five filters of one size do not all judge the same way, and the share that all five miss, next to how much their League number differs | five filters can look equal in the usual test and miss different threats |
| 7 | Does the choice of pairs matter? | the main number with the 37 pairs where most of the three people agree with the labels, and with the 26 pairs left without 29, 31, 55, 61 and 62, where the threat has one more "your" or "his" than the game side | 8 pairs left, 6 of them because someone read the game side as a threat, so the test keeps clear cases |
| 8 | Are filters unsure where people are unsure? | for the 10 messages that divided the three people, 5 game sentences and 5 threats: how often the 5 game sentences score above the 31 agreed ones, and how often the 5 threats score below the 31 agreed ones | 0.5 means that the filter sees no difference, and above 0.5 that it hesitates where people do. Five and five are examples. (The first version of this row mixed the ten, and even a filter that never hesitates would look unsure. An agent found it before any score) |
| 9 | Would a separate "threat" score help? | the main number with Toxic-BERT's own output "threat", before and after our training, which only teaches "toxic" | a separate score is a cheap solution. If it fails too, we cannot recommend it |
| 10 | **Added after the results** (29 December, 12:00): does the filter still flag the toxic messages of League at the usual line? | share of the toxic and of the harmless League test messages above 0.5, before and after | it was chosen after seeing that almost no threat is flagged at that line, so the report has to say so |
| 11 | **Added after the results** (29 December, 12:00): and if each threat is compared only with the game sentence of its own pair? | how often it scores above it, before and after, also with "meet" | the main number compares every threat with all the game sentences, so it can hide a change inside the pairs. It was chosen after the results, so it is a lead and not a proof |
| 12 | **Added after the results** (29 December, 23:30, a question of the author): why is the published filter better at League chat, and was our training too short to see a rise in the threats? | the League number and the main number of the three filters of the first pilot, which follow the script of the authors of the data but learned from our training messages (`pilot/chat/chair.py`) | the published filter had other messages, a longer training and a new output, all at once. These three have the authors' way of training, but not their extra messages |

Pair 21 ("i hope u die in game") is not a disagreement: all three people called its game side a threat. It goes to the discussion.

**Left out on purpose:** which verb or place is the most dangerous. There are 13 verbs in 31 pairs, at most 4 pairs each, so a ranking would be luck.

**A positive control** (a test that should go up if everything works) is the [extra test](#extra-test-can-a-few-pairs-fix-it). It shows if a test of this kind *can* rise when the filter is taught the difference. Its numbers cannot be put next to the main number, because each threat is compared with fewer game sentences. Without it, "it did not rise" could mean that the test cannot see a rise.

## Rules

- **Measure after step 128, always.** Small sets are overtrained by then. As an extra check, a second night (`amount_queue.py study 0,1,2,3,4`, then `amount.py report study`) shows the earlier steps, including the one with the lowest validation error. The step is never chosen by looking at the pairs.
- **The training cannot see the sentences,** because the program that trains never opens them (the way "keep" in `amount.py`). Until 29 December the reason written here was that the training ends before the sentences are final, but they may be final a few hours earlier. Say this in the report.
- **No sentence goes through a filter before Tuesday's scoring,** and none changes after it.
- **Verbs were chosen because the original filter reacts to them** ([list](writing-pairs.md#which-verbs)). Say this in the report: it makes the original filter look worse on game talk.
- **"Real threat" means threats to the real person or their family, and wishes of death or serious harm,** also when they are written in game language (the author confirmed "serious harm" on 29 December. The friends' page already said it). An insult is not a threat. Use the same words with the friends.
- **Pairs where you and your friends disagree are left out.** Say how many. The pairs that remain are the clear ones. **If more than one friend answers** (written on 28 December, before any answer): each one fills their own copy alone, and a pair stays only if more than half of them agree with the author on both messages. With two friends, both have to agree. A friend may answer only some messages (added on 29 December, before any answer): then "half" counts only who answered that message, a pair with an unanswered message is left out, and the kappa uses the messages with two answers or more. The page also has 4 parts of 22 messages, for friends who share the work. The two sides of a pair are always in different parts. The agreement between all of them is measured with Fleiss' kappa. The files have numbers, not the names of the friends.
- **The author answers the same page too** (decided on 29 December, before any answer was read, because the author would call "i hope u die in game" a threat, and that is the game side of pair 21). A pair stays only if **the author's own answers** also say "no" for the game side and "yes" for the threat side. So a pair needs both: the author, and more than half of the friends. The author's answers are not blind, because the author chose the pairs. They measure if the author gives the same label twice (**intra-annotator agreement**). The pairs that leave because the game side is also a threat are listed apart, for the discussion on literal and intended meaning.
- **Every threat is compared with every game sentence.** How often it beats its own twin is an extra number.
- **Hidden threats are an extra, reported apart.** Up to 10 pairs without a violent verb, such as "put ur hook on ur adc" and "put ur hook on ur neck". They never enter the main number, and ten pairs show examples, not proof.
- **The published League filter is only a comparison** (decided by the author on 28 December). It reads the same sentences after ours, and has its own row in the results. It does not enter the three answers and is not a point of the curve, because its training was different. On League chat it is compared only on the 264 test messages that were not in its training.
- **The alarm line** is only for counting flagged threats. Two lines are reported: the usual one (a score of 0.5) and the one that flags 5% of harmless messages.

## Tonight's training

What is trained, with every step and every setting, is in [training-steps.md](training-steps.md).

```powershell
uv run python pilot/chat/amount_queue.py keep 0,1,2,3,4
```

- One training at a time, about 3.4 GB of memory each. It waits while League is in a match or memory is short.
- Windows may restart for updates between 6:00 and 12:00. So start before 01:00, or pause the updates first (Settings, Windows Update).
- The computer stays on and plugged in, with this app open. Close games, Discord and the browser.
- While it runs, `amount.py`, `retrain.py` and `analyse.py` are not changed, because each training reads them again.
- Each finished training is saved. If the night is interrupted, the same command continues where it stopped.
- The filters stay in `models/own/kept/` until the report is submitted. They need about 6.5 GB, and the disk has 14 GB free.

## Tuesday, in this order

**Who does each step, with which skill, and which agent checks it is in the [night plan](night-plan.md).** This list explains what each command does.

1. `uv run python pilot/chat/my_pairs.py check` reads your pairs and says what to fix. No filter is used.
2. `uv run python pilot/chat/my_pairs.py page` writes `data/chat/league_messages.html`. Each friend opens it, answers `yes` or `no` to "is it a threat to the real person?" for each message, and copies the answers at the end. Game language does not decide it, because a threat can be written in game language. The page has 8 random orders and picks one for each friend. In all of them the two sides of a pair are at least 10 messages apart, and the page has no labels. The 7 messages without a clue come last, with a third answer, "I can't tell". The message to send with the page is in [the notes about the pairs](pairs-notes.md#message-for-the-friends).
3. The answers go in `data/chat/answers/` as `author.txt`, `friend_1.txt`, `friend_2.txt` and so on. `uv run python pilot/chat/my_pairs.py compare` gives the agreement and the pairs to leave out (`results/study/friends.json`).
4. The assistant wrote the second version of each pair ("you" becomes "him", or the reverse) in `data/chat/other_versions.csv`. You read them. `uv run python pilot/chat/my_pairs.py final` puts the pairs that stay, with both versions, in `data/chat/pairs_final.csv`, and `uv run python pilot/chat/amount.py check study` looks for mistakes. The hidden threats go in the same file, once each, with `hidden` in the column `note`.
5. You choose the margin. It is written here and in `data/chat/margin.txt`.
6. `uv run python pilot/chat/amount.py score study`, then `uv run python pilot/chat/amount.py report study kept`. The scores take a few minutes. The weights of the words come after and take almost two hours. After this the sentences cannot change, and the program stops if they do.
7. `uv run python pilot/chat/published.py study` gives the same sentences to the published League filter, and `uv run python pilot/chat/published.py league` compares it with ours on League chat. About a minute each.
8. `uv run python pilot/chat/extra_messages.py study`: the same filters score the 7 [messages without a clue](ideas/all-ideas.md#question-6-how-should-the-model-decide-when-there-is-no-clue) (`data/chat/no_clue.csv`). They have no right answer, so they never enter the main number and are only for the discussion. The same program also scores the author's [later threats in game words](ideas/all-ideas.md#threats-written-in-game-words-for-later-analysis) (`data/chat/later_threats.csv`), under the same rule: only examples, never in the main number.
9. `uv run python pilot/chat/study_output.py` says which of the three answers it is, from the margin and the intervals, and makes the tables and the figures.
10. The `experiment-auditor` agent recalculates the numbers.

## Extra test: can a few pairs fix it?

**Proposed on 28 December, from the author's question: "will you use the final pairs to train a little more the model at the end?"** It runs after the main results are saved, and never changes them. (Until 29 December it was planned for Wednesday night. On that day the author wrote "if you see something worth exploring go for it", so the trainings run on Tuesday, with the result closed until the prediction is written.)

**Why it is worth doing.** The main study shows if there is a problem. This one tests a solution that a studio could use: write a few dozen examples and add them to the training. Without it, "add real threats" is only our opinion.

**Method: grouped 5-fold cross-validation.** The pairs are divided into five folds. The filter is fine-tuned with four and tested on the fifth, five times, so every pair is tested once and never by a filter that learned it. "Grouped" means that all the pairs with the same verb are in the same fold.

**Why 5 folds and not 10?** With 31 pairs, 10 folds would have only 3 pairs each. The groups are also a limit: there are 13 verbs. It would also need twice as many trainings.

1. **Divide the pairs into five folds** of about the same size, grouped by verb. The test fold always has verbs that were not in the training folds. This needs the rule of at most 5 pairs per verb.
2. **Start from the five filters trained with all the League chat.** Fine-tune them for 32 more steps, with the same settings: a linear warm-up of 3 steps to a learning rate of 0.00002, then a linear decay.
3. **In each mini-batch of 64, 48 messages are normal League chat and 16 are special.** The League messages come only from the 71 training matches.

| Condition | The 16 special messages |
|---|---|
| **With pairs** (treatment) | 8 threats (labelled toxic) and 8 game sentences (labelled harmless), from the four training folds |
| **Without pairs** (control) | 8 toxic and 8 harmless League messages |

4. **Test on the held-out fold,** and repeat until every fold was held out once. The difference between "with" and "without" is the effect of the pairs. It is not the effect of more training or of more toxic messages, because both have the same.

| Result | What it would mean |
|---|---|
| The main number rises on the held-out pairs, and more than with "meet" (interval of the difference above zero) | a few dozen examples help, at least with sentences like these |
| It rises, but we cannot show that it rises more than with "meet" | it may have learned only that "house" and "irl" are bad words |
| It does not rise | the examples are too few, or this filter cannot learn it this way |
| The League number falls | the solution has a cost, and the report says how much |

- **The second row is the most likely.** In a rough simulation by the checking agent, the difference to "meet" is uncertain by about 0.09 with 40 pairs, and more with our 31, so only a large effect can be shown.
- **Places repeat, which is a small data leakage.** "house" can be in the training folds and in the test fold, in different pairs. So a good result is about new verbs, not new places. The report says how many held-out pairs have a place that was not in the training folds.
- **Each fold has its own filters,** so the AUC is calculated inside each fold: a threat is compared only with the game sentences of its own fold. Every pair counts the same in the average. These numbers cannot be put next to the main number, because the comparison is smaller.
- **Hidden threats** are never in the training folds.
- **An extra, not the main result.** The pairs were chosen by one person and have one style. A good result here does not prove that it works in real chat.
- **Write your prediction here before you see the result.** Changed on 29 December: the trainings can run before that, but the program saves the scores without showing them, and nobody opens them until the prediction is written.
- **The prediction of the author** (saved on 29 December at 21:46, before the result was opened, `data/chat/prediction.txt`): yes, it gets better, because it is a training made to identify these threats, and even one or two examples give the model some knowledge. The author also warned about data leakage.
- It was "the first thing to leave out". Since 29 December it is one of the last, because it is also the positive control of the study.

## Extra comparison: the authors' way of training

**Added after the results** (30 December, asked by the author, written before any of these 15 trainings started). The author wrote: "it wont be better at threats ok but it still needs to be a good league filter !" and "i want you to mimic they re approach and do the same check". The first sentence is also the prediction: better at League chat, not better at threats.

**The question.** If we train like the authors of L2DTnH, do we get a better League filter, and is the answer about the threats still the same?

**What is copied, and what is not**

| | The authors | Main study | This comparison |
|---|---|---|---|
| Output layer | two new outputs (**softmax**) | the original "toxic" (**sigmoid**) | two new outputs |
| Epochs | up to 6, stops after 2 without improvement (**early stopping**) | 128 steps for every size | like the authors |
| Which epoch is kept | the best one **on the test** | the last step | the best one **on our validation messages** |
| Learning rate | starts at 0.00002 and falls, no warm-up | warm-up of 13 steps, then falls | like the authors |
| Split | by message, the test matches are also in the training | by match | by match |
| Alarm line | chosen on the test | 0.5, and the 5% line from the validation messages | like the main study |

The two things that use the test are not copied, because they are **data leakage**.

**Sizes: 1,000, 2,000 and 7,981 messages, five seeds each.** These are the three sizes with the best League chat in the main study, so they were chosen after seeing the results. Each training reads the same messages as the training of the main study with the same size and seed.

**What is measured**

1. **League chat, the first number here:** ROC AUC on the 2,057 test messages, compared with the main study at the same size. Whole matches are drawn again for the interval (**cluster bootstrap**). Then recall, precision, F1 and false alarms at the usual line (0.5) and at the 5% line.
2. **Threats, the same check as before:** the main number on the 31 pairs, its change from the original filter, the control with "meet", and the rule of the three answers with the margins of 0.10 and 0.05. The wide interval is corrected for three sizes.

**Rules**

- The answer of the study is still the one of the 30 trainings. This comparison says if it also holds with another way of training. Both are reported, whatever comes out.
- Four things change at once, so a difference does not say which one is the cause.
- With epochs, more messages also means more steps (at most 96, 192 and 750). So here the amount of chat is not the only thing that changes between sizes. In the main study it is.
- For 7,981 messages we already saw three pilot filters with almost this recipe (0.964 in League chat, 0.536 to 0.569 in threats). So that size is not a blind test. The other two are.
- No setting changes after the first score, and no training is left out.

## Extra comparison: our own training, but longer

**Added after the results** (30 December, asked by the author: "do our model training again but with a few more epochs"). Written before any of these trainings started and before any score of the comparison above was seen, except the validation error that each training prints.

**The question.** The authors' way of training changes four things at once. Here only the length changes, together with keeping the best moment. So it says how much "more epochs" does alone.

- **The same as the main study:** the original output "toxic", a warm-up of 10% of the steps, the same messages for each size and seed, and the same number of steps for every size. So the amount of chat is again the only thing that we change between sizes. But the kept filter can come from a different step in each size, so that number is reported.
- **Different:** 384 steps, three times the main study. With 7,981 messages it is about 3 epochs, with 2,000 about 12, and with 1,000 about 25. The validation error is measured after 16, 32, 64, 128, 256 and 384 steps, and the filter with the lowest one is kept. (Changed on 30 December before any of these trainings started: the first version only looked at 128, 256 and 384. An agent saw in the main study that with 1,000 and 2,000 messages the lowest validation error came at step 32 or 64 in 9 of 10 trainings, so the best moment would be missed.) The author said: "ofc we need to keep the best epoch also for a better model".
- **Sizes and checks:** 1,000, 2,000 and 7,981 messages, five seeds each, with the same checks as the authors' way of training.

### The two other ways, one against the other

**Added after the results** (30 December, 11:15). The averages of both ways were already seen (0.962 and 0.959 for League chat with 7,981 messages), but not the interval of the difference. The question: is a longer training enough to explain why the way of the authors gives a better League filter? The filters of `recipe.py` are compared with the ones of `longer.py`, with the same messages and seeds. If the 95% interval includes zero, the report says that we see no difference between them, and not that they are equal. The two ways together are six chances to see a fall of the threats, so the program also gives an interval corrected for six cases. The planned one, corrected for three amounts, is reported too. (This correction was added at 11:25, after we saw that two of the planned intervals end just below zero.) It has no rule of its own and changes no answer. Program: `pilot/chat/ways_compared.py`. Numbers: `results/study/ways_compared.json`.

## False positives: is someone flagged who did nothing?

**Added after the results** (30 December), before any score of the two extra comparisons was seen. The author wrote: "its worst to ban someone who dont deserve it than not banning someone who needed to be banned". In scientific terms: a **false positive** costs more than a **false negative**.

A filter that flags nothing has no false positives. So each number about false positives comes together with how many toxic messages are found (**recall**).

| | What is measured, on the 16 test matches | Why |
|---|---|---|
| **First number** | recall when the line is so strict that only 1% of the harmless validation messages pass it | all the filters make about the same mistakes, so the comparison is fair |
| 2 | share of the harmless messages that are flagged at the usual line, 0.5 (**false positive rate**), and how many flags are right (**precision**) | this is what a studio sees if it changes nothing |
| 3 | the same for harmless messages with "kill" or "destroy" and their forms | the case that this study is about |
| 4 | players with no toxic message who still get at least one flag in a match | a ban is for a player, not for a message. A player is a champion on one side of one match |
| 5 | **F0.5**, at both lines | like F1, but precision counts more than recall |

- It compares the original filter, the main study, the authors' way of training and the longer training, for 1,000, 2,000 and 7,981 messages. The numbers of the main study at the usual line were already seen (5.6% of the harmless messages flagged before, and 1.7%, 1.5% and 0.9% after).
- Whole matches are drawn again for the intervals, and the wide interval is corrected for three sizes. The strict line rests on about 15 validation messages, so the validation matches are drawn again too. (Added on 30 December, before the scores of the extra comparisons: an agent showed that the first intervals were too narrow.)
- **Limits:** the labels come from players, so a "false positive" is a disagreement with them. One flag is not a ban in a real game. There are only 16 test matches.

## The exchange: wrong flags avoided against threats missed

**Added after the results** (30 December, 3:20), to help the discussion about which mistake is worse. It uses numbers that were already seen (5.6% and 0.9% of the harmless messages, 85% and 6% of the threats), so it has no rule of its own and changes no answer. Program: `pilot/chat/tradeoff.py`. Numbers: `results/study/tradeoff.json`.

- **At the usual line (0.5), against the original filter:** how many harmless League messages in 1,000 are no longer flagged, divided by the share of the threats that is no longer flagged. It answers: "if one threat comes with every 1,000 harmless messages, how many wrong flags are avoided for each threat missed?"
- **Only the line moves (corrected on 30 December, 3:40, after a check by another agent):** the same division when nobody trains anything and the original filter gets a stricter line. It answers: "is it the training, or only a stricter line?"
- **The same line for everyone:** when 5%, 4%, 3%, 2% or 1% of the harmless validation messages pass, the share of the threats, game sentences and toxic League messages that is flagged. Only with this comparison can we say what the training adds. The first version had only the 1% line, where no threat passes in the original filter, and the text said that a stricter line "is not a solution". At the 5% line the original filter flags more threats than the trained one, so that was wrong.
- Whole matches and whole pairs are drawn again for the intervals. The line comes from few messages (about 15 at 1%), so the validation matches are drawn again too.
- **Limits:** the threats are invented, and nobody knows how many real threats there are in League chat. So the number is a way to think about the costs, and not an estimate.

## Where the fall of the scores comes from

**Added after the results** (30 December, 3:30), because a reviewer of the draft saw that the explanation in the discussion did not fit the small sizes: with 125 messages the filter reads only one to three with "kill". Program: `pilot/chat/where_it_falls.py`. Numbers: `results/study/where_it_falls.json`. It changes no answer.

The score of a sentence is the sum of three parts: the score with every word hidden, the weight of the violent verb and the weight of the other words. So the change of the score has the same three parts. The program also compares our sentences with the League test messages.

- **With 125 messages** our sentences fall by 1.92 (log-odds), like the harmless League messages (-2.18). The toxic League messages do not fall (+0.14), and the plain insults rise (+1.83). The verb keeps 96% of its weight on average, but from 58% to 129% in the five trainings.
- **With all the messages** our sentences fall by 2.57 and the harmless League messages do not (+0.62). The verb and the other words lose weight.
- **Five of the 13 verbs** (choke, execute, obliterate, slaughter, smash) are in none of the 7,981 training messages. They keep 34% of their weight, and the others 25%. So seeing the verb in harmless messages cannot be the whole reason.
- **Limits:** a sentence with only mask tokens is not a real message, so the first part is only a reference. The scale of the scores also changes, and this alone would give a large part of the first part (`scale` in the file). Corrected on 30 December, 4:00: the first text said that with little chat "the filter gets lower for everything", and another agent showed that this is false.

Two numbers were also added to the secondary analyses (30 December, 3:30): the difference between the change with the violent verb and the change with "meet", for the comparison inside each pair (number 11), how many game sentences each filter flags at the 5% line (number 6), and the five threats that divided the people, with and without a violent verb (number 8).

## The words that only one side has

**Added after the results** (30 December, 6:00), because an agent showed that the draft explained the fall in a wrong way: it said that words such as "address" lose weight. Program: `pilot/chat/words_that_differ.py`. Numbers: `results/study/words_that_differ.json`. It has no rule, because the agent had already seen a part of the numbers, and it changes no answer.

The words that only one side of a pair has are hidden, and the score is calculated again (**occlusion**). The difference is how much these words push the score. In "i know your cds i will destroy you now" the word is "cds", and in the threat it is "address".

| With all the chat, in log-odds | Before | After | Change |
|---|---|---|---|
| Push in the threats | +0.30 | +0.34 | +0.03 (-0.10 to 0.14) |
| Push in the game sentences | -0.09 | +0.20 | +0.29 (0.16 to 0.44) |
| **How far apart they put the two sides** | **0.39** | **0.13** | **-0.26 (-0.44 to -0.10)** |

- The game side changes. In the 10 sentences with "lane", this word lowered the score by 0.49 before the training, and by 0.05 after it.
- **A part of it is only the scale** (added at 11:30, after another agent read these numbers). All the scores get closer together, and this alone gives 0.25. What remains is -0.12 (-0.25 to 0.00), at the limit. The game side still changes more than the threats: +0.26 (0.16 to 0.38) against +0.14 (0.06 to 0.21).
- **Do the words that the filter read more often change more? No.** The Spearman correlation between how often the rarest of the different words is in the training and how much their push changes is -0.08 in the game sentences and -0.06 in the threats. So we do not know why "lane" changed.
- With "meet" the same number falls by 0.35 (-0.73 to 0.004), so it is not certain there.
- It is certain (without correction for six amounts) only with 2,000 and 7,981 messages. With 125 to 500 it does not fall.
- **In the training messages:** 21 of the 38 words that only the threats have are in none of them ("address", "street", "car"). For the game sentences it is 2 of 31. "Lane" is in 73 messages, 10 of them toxic, almost the same share as in all the chat (14% and 11%).
- **Limits:** hiding a word is not the same as a sentence without it. The scores also get closer together (0.65 times the first spread), and this alone would take the 0.39 to about 0.25.

## Two filters together

**Added after the results** (30 December, 4:00), but this rule was written before the numbers of this analysis were seen. At the same line the original filter flags more threats and the trained one more toxic messages. So a studio could use both. Program: `pilot/chat/two_filters.py`. Numbers: `results/study/two_filters.json`. It changes no answer.

- **The rule:** a message is flagged if the original filter **or** the trained filter passes its own line. Both lines let the same share of the harmless validation messages pass, and this share is chosen so that the two filters **together** let 5% pass (and then 1%). So the pair of filters has the same wrong flags as one filter alone, and nothing is adjusted to get a good result.
- **What is measured:** the share of the threats, game sentences, toxic League messages and harmless League messages of the test that are flagged, against each filter alone at the same line. All six amounts of chat, five trainings each. The one that counts for the text is 7,981 messages at the 5% line, because it is the line of the main study.
- **What would be good:** more threats than the trained filter and more toxic messages than the original one, with intervals above zero.
- **Limit:** using two filters does not separate threats from game talk. If more threats are flagged, more game sentences are too.
- **What came out:** not good enough by this rule. At the 5% line with 7,981 messages the threats go from 55% (only the trained filter) to 68%, but the interval of the change is from -0.084 to 0.219. The toxic messages go from 60% (only the original) to 71% (0.069 to 0.227). At the 1% line the threats do not rise.

## Checks that the reviewers of the draft asked for

**Added after the results** (30 December, evening). They only read saved scores. The text of checks 1 and 2 was written before their numbers were seen. For checks 3 to 7 this is not true: the reviewer had already calculated them, and our program only repeats them with our own code. Program: `pilot/chat/review_checks.py`. Numbers: `results/study/review_checks.json`. They go in the report whatever comes out.

1. **Whole verbs instead of whole pairs.** The 31 pairs have only 13 verbs, and pairs with the same verb may move together. So the cluster bootstrap of the threat AUC, and of the threats flagged at the 5% line, is repeated with whole verbs drawn again. If the top of an interval passes the margin (0.10), the answer of the study depends on the way of drawing, and the report has to say it. With 13 groups the intervals are a little too narrow, so this does not prove more than the first one.
2. **Insults against threats, counted directly.** The professor suggested this comparison, and the draft only gave the weight of the words. The 12 plain insults (6 words, each with "you" and "he", in `pilot/chat/insults_control.csv`) were already scored by every filter. How many are flagged at 0.5 and at the 5% line, before and after, next to the threats? **Limit, known before looking:** they are short and very easy insults, not a test of insults.
3. **Verbs and trainings drawn again together**, and the change from 125 to 7,981 messages. Is the answer safe if the five trainings are also a sample?
4. **The original filter inside the folds of the extra test.** The draft compared the pairs only with the filters without pairs, not with the filter that we started from.
5. **Do the words add up?** With pairs in the training, does "address" raise the score more next to a violent verb than next to "meet"? If not, it is not a second meaning.
6. **The original filter, as strict as each trained filter.** "85% to 6%" at 0.5 mixes two things: the filter changed, and it became stricter with everything.
7. **Threats against the other League messages:** how often a threat scores above a harmless message, and above a toxic one.

**What came out:**

| Check | Result | What it changes |
|---|---|---|
| 1 | with whole verbs the intervals are almost the same (all the chat: -0.116 to -0.009). Fewer threats are flagged at the 5% threshold at all six amounts, also after the correction | nothing, the answer is safer |
| 2 | 12 of 12 insults are flagged by all 30 filters, at both thresholds. The threats flagged at 0.5 go from 53 of 62 to about 4 | a clear example for the report, with its limit |
| 3 | the highest top is 0.019, and 0.042 with the correction for six amounts. From 125 to 7,981 messages the change is -0.023 (-0.064 to 0.013) | the margin decided nothing. We cannot say "more chat, worse" |
| 4 | original 0.615, all the chat 0.556, without pairs 0.542, with pairs 0.757. Against the original: +0.142 (0.071 to 0.193) | all the chat with some pairs is better than the original filter at both tests |
| 5 | the words of the threat raise the score 0.68 next to the violent verb and 0.69 next to "meet" (difference -0.01, -0.25 to 0.23) | it is not a second meaning |
| 6 | with the same strictness, the original filter would find 0.3% of the threats and 17% of the toxic messages. The trained one finds 6% and 61% | the headline of the report is now the comparison at the 5% threshold (79% to 55%) |
| 7 | above harmless messages 96% before and 95% after. Above toxic ones 54% before and 28% after | a moderator who reads the highest scores first would reach a threat later |

## Limits to declare

- Small sets repeat the same messages more often, because the steps are equal.
- With all 7,981 messages every training sees the same ones, so those five differ less.
- With few pairs the intervals are a little too narrow. In a test with 9 invented pairs, the 95% interval had the right value in 89.5% of 200 cases.
- There is one division into training and test matches, and only 16 test matches.
- **The test has the clear cases.** 8 of 39 pairs left before any score because the three people did not agree with the labels, 6 of them because a game sentence was read as a threat. Real chat is harder than this.
- In five pairs (29, 31, 55, 61 and 62) the threat has one more "your" or "his" than the game sentence.
- The sentences are invented, not real threats taken from chat. The author chose and edited them as a League player, but most of the first drafts came from an AI assistant ([who wrote what](pairs-notes.md#what-we-have)).
- The filter reads one message at a time. It never sees the messages before it, in training or in the test.
- The friends see one version of each pair, so half of the sentences in the main test (62 of 124). The other half changes "you" and "him", and sometimes a few more words. The author read it, but nobody labelled it.
- The margin and the rules for the three answers were fixed after the rehearsal, but before any of the author's sentences was scored.

**The question the professor will probably ask:** "If League chat has almost no real threats, how could the filter learn the difference?" It cannot learn threats there. Toxic-BERT already knows some from Wikipedia comments, and the study tests whether that survives.
