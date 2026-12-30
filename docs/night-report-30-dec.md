# What happened on 30 December

**Last update: 11:45.** Everything that you asked for is done: the draft of the report, the 30 extra trainings and the false positives. The report of the day before is in [night-report.md](night-report.md).

## In short

| You asked | State |
|---|---|
| a draft of the whole report, with the discussion | **ready**, [main.tex](../report/main.tex): 6 pages with the references, and two pages of appendix |
| train like the authors of the data | **done**, 15 trainings. [A better League filter, not better at threats](#training-like-the-authors-a-better-league-filter-not-better-at-threats) |
| train our filter for longer and keep the best moment | **done**, 15 trainings. [As good as the authors' way in League chat, not better at threats](#training-ours-for-longer-the-length-explains-most-of-the-gain) |
| test the false positives | **done** for the original filter and the three ways of training |
| other agents look for problems | seven readings. They found real mistakes, all listed [below](#what-the-agents-found) |

**The answer of the study is the same: no useful sweet spot.**

## How to read the draft

The text has three colours. They have to disappear before you submit.

| Colour | What it means | What you do |
|---|---|---|
| **blue** | something that you really said or wrote during the project | check that it still sounds like you |
| **purple** | an opinion that I suggested. You never said it | keep it only if it is true for you, or change it |
| **orange** | still missing | only one is left: you decide the address of the code |

The black text is also a first version written by me. The report is graded on your reflections, and you may have to defend them. So read it with a pen, and rewrite what you would say in another way.

## Training like the authors: a better League filter, not better at threats

You said: "it wont be better at threats ok but it still needs to be a good league filter". **Both parts are right.** With all the chat (7,981 messages, five trainings of each):

| | Original | Our training | Like the authors |
|---|---|---|---|
| League chat (ROC AUC) | 0.864 | 0.937 | **0.962** |
| Real threats above game talk (ROC AUC) | 0.593 | 0.535 | 0.538 |
| Toxic messages found, with a very strict line (1%) | 21% | 59% | 63% |
| Toxic messages found, at the usual line (0.5) | 62% | 61% | 67% |
| Harmless messages flagged, at the usual line | 5.6% | 0.9% | 1.4% |
| Players without any toxic message who get a flag | 34% | 8% | 10% |

- **League chat:** the gain over our training is certain with all the messages (+0.025, from 0.010 to 0.038). With 1,000 and 2,000 messages no difference is shown.
- **False positives:** at the usual line it finds more toxic messages, but it also flags a few more harmless ones. With the same share of wrong flags, the 63% against 59% is not certain.
- **Threats:** the same answer as the main study, no useful sweet spot, with both margins.
- **One number that changes:** at the usual line it flags 18% of the threats and 17% of the game sentences. In the main study it was 6% of each. So how quiet the filter gets depends on how we train it, but it still does not separate the two sides.

We did not copy one thing: they choose the best epoch on the test, which is data leakage. We choose it on the validation messages.

## Training ours for longer: the length explains most of the gain

You asked: "do our model training again but with a few more epochs". The way of the authors changes four things together (the new output, the length, no warm-up, and the best epoch is kept). Here only two change: up to 384 steps and not 128, and the best moment is kept. With all the chat:

| | Our training, 128 steps | **Ours, longer** | Like the authors |
|---|---|---|---|
| Steps of the filter that we kept | 128 | 256 (about two epochs) | 250 (two epochs) |
| League chat (ROC AUC) | 0.937 | **0.959** | 0.962 |
| Real threats above game talk (ROC AUC, 0.593 before) | 0.535 | **0.527** | 0.538 |
| Toxic messages found, with a very strict line (1%) | 59% | **62%** | 63% |
| Harmless messages flagged, at the usual line | 0.9% | **1.2%** | 1.4% |
| Players without any toxic message who get a flag | 8% | **10%** | 10% |
| Threats flagged, at the usual line | 6% | **16%** | 18% |

- **"How is theirs so much better?"** You asked this on the 29th, and now there is an answer: mostly because they train for longer. The difference between our longer training and theirs is 0.003, and it can be zero (from -0.001 to 0.009). So more steps are enough for most of the gain (0.022 of 0.025), without the new output layer.
- **Was our training too short?** For the best League filter, yes. For the question of the study, it does not matter: with every way of training, the threats do not rise.
- **More epochs only help with a lot of chat.** With 1,000 and 2,000 messages the best moment came very early (step 32 or 64), and those filters are a little worse at League chat than the ones of the main study (0.009 lower). They have fewer steps than the 128 of the main study, so these two amounts do not really test "longer". Our rule was to keep the lowest validation loss, and in 14 of the 15 trainings a later moment had a better validation AUC.
- **Threats:** the same answer, no useful sweet spot, with both margins. The average falls in all six new cases. With the correction of our plan (three amounts) one fall is certain: our longer training with all the chat (from -0.144 to -0.003). With a correction for all six, none is. The report gives both.

**If the professor asks "why did you not use the better training in the main study?"**: because the rules and the 128 steps were fixed before the results. Changing them after seeing the numbers would be choosing the training that looks better. So the 30 trainings give the answer, and the others show that it does not depend on the way of training.

## The new idea: is it the training, or only a stricter line?

You said that it is worse to ban someone who does not deserve it. So I counted what the training exchanges, for every 1,000 harmless messages:

| | Before | After all the League chat |
|---|---|---|
| Harmless messages flagged | 56 | 9 |
| Threats flagged | 85% | 6% |

If there is one real threat for every 1,000 harmless messages, the training avoids about **60 wrong flags for each extra threat that it misses**. That sounds like a good deal for bans.

**But an agent found that you do not need the training for this.** If you take the original filter and only make its line stricter, until it avoids almost the same number of wrong flags, you get 54, almost the same deal. So the fair comparison is with the same share of wrong flags for both:

| Harmless messages that pass the line | Threats found, original | Threats found, trained | Toxic messages found, original | Toxic messages found, trained |
|---|---|---|---|---|
| 5% | **79%** | 55% | 60% | **74%** |
| 1% | 0% | 5% (too uncertain to compare) | 21% | **59%** |

So what the training really gives is **more toxic messages found with the same number of wrong flags**. For the threats it is worse at the 5% line. This is the clearest way to answer "is the League filter good?": yes for normal toxic messages, no for threats.

## One more idea that I tested: the two filters together

If the original filter finds more threats and the trained one finds more toxic messages, can a studio use both? A message is flagged if one of them flags it, with the same number of wrong flags in total. I wrote the rule before I saw the numbers.

| With 5% of the harmless messages passing | Threats found | Toxic messages found |
|---|---|---|
| only the original filter | 79% | 60% |
| only the trained filter | 55% | 74% |
| **both together** | 68% | 71% |

It looks good, but **it does not pass the rule**: the change in the threats, from 55% to 68%, can be anything from -8 to +22 points. With the stricter line it does not help at all. So the report says that it is not a clear solution, in the appendix.

## Why the scores fall: it is not the same with little and with a lot of chat

Change of the score (in log-odds, a negative number means "less toxic"):

| League messages | Our violent sentences | Harmless League messages | Toxic League messages | Weight that the violent verb keeps |
|---|---|---|---|---|
| 125 | **-1.92** | **-2.18** | +0.14 | 96% |
| 7,981 | **-2.57** | +0.62 | -0.02 | 27% |

- **With 125 messages** our sentences fall together with the harmless messages. The filter sees only one to three messages with "kill", so it cannot learn much about the word. It puts our sentences on the "harmless" side, and keeps the insults high.
- **With all the chat** only our sentences fall. Now the violent verb and the other words lose their weight.
- **It is not only the verb "kill".** Five of your verbs (choke, execute, obliterate, slaughter, smash) are never in the training messages, and they also lose two thirds of their weight.

**And why does the rest of the sentence not help?** I hid the words that only one side has, like "lane" and "address", to see how much they push the score:

| | Before | After all the chat |
|---|---|---|
| "lane" (10 game sentences) | lowers the score by 0.49 | lowers it by 0.05 |
| how far apart these words put a threat and its game sentence | 0.39 | 0.13 |

Before, "lane" told the filter "this is not so bad". After the training it says almost nothing. But be careful with two things:

- **A part of this is only the scale.** After the training all the scores are closer together, and this alone brings 0.39 to about 0.25. The rest, down to 0.13, is at the limit of being certain.
- **We do not know why "lane" changed.** In the morning I told you that it is because "lane" is in toxic and in harmless messages. An agent tested it, and the data does not support it: the words that the filter read more often did not change more. "cds" is in no training message, and it changed more than "lane".

What we do know: of the 38 words that only your threats have, 21 ("address", "street", "car") are in **none** of the 7,981 training messages. So the training had almost no examples of that side. This is now in the discussion.

An example with people: a new referee who sees 125 fouls learns which ones are never called and stops calling everything that looks like them. After 7,981 fouls, hard contact itself does not look like a foul any more, not even a kind of contact that the referee never saw before.

## What the agents found

The complete lists are in the [error log](error-log.md#thirteenth-round-the-first-full-draft-of-the-report-30-december-300) (rounds 13 to 16). No number was wrong in the last two checks. The words were sometimes too strong:

- "A stricter line is not a solution" was wrong. It is the table above.
- "This points to a real loss" was too strong. Inside each pair the threats win less often after the training (76% to 60-65%), but with "meet" they also win less often, and the difference between the two is not certain.
- **The hardest question that the professor can ask:** against the 57 real League messages with "kill" or "destroy", the threats go from 64% to 83%. Is that not a sweet spot? The answer: our invented game sentences rise as much (58% to 80%), so the filter calmed down more about real game talk than about our sentences. It still does not separate the two sides. The report says this in the results and in the limits. Be ready for it.
- **About "gg we ll bomb ur base":** I had written, as if it were you, that a player knows that it is a threat. But you labelled it as game talk, and one friend said threat. Only after the results you wrote "no one says he will bomb ur whole team". Now the draft says both things. Check that it is true for you.
- **The explanation with "address" was wrong.** The draft said that words such as "address" lose weight. But "address" already lowered the score before the training, and the words of the threats together push as much as before. It is the game words that changed (see above).
- The rehearsal gave the opposite sign for the threats (0.593 to 0.633), and the draft did not say it. Now it does.

## What went wrong

**Python stopped without an error.** At 1:54 the Python of the Microsoft Store did not start any more. The queue looked alive but did nothing, so we lost 1 hour and 20 minutes of training. The project now uses another Python (from uv), with the same version of every library. Eight steps of training gave exactly the same filter as before, so nothing had to be repeated.

## For you to do

1. **Read the draft and change it.** Start with the purple sentences, and check the blue ones. A new blue one is "I did not expect this to be better at threats", from your message about training like the authors. The most important one: do you accept that a filter misses a real threat, to avoid bans that are not fair? Now it says that a ban and a threat should not have the same rule.
2. **The margin.** The draft says why 0.10: it is a little more than what League chat gained in the rehearsal (0.075). Check that you agree, because you chose it.
3. **The address of the code.** The report needs a public link. I pushed nothing. Before it is public, the history must be cleaned, because old commits describe the projects of other students.
4. The email to the professor and the topic in the sheet, if you did not do them yet.
