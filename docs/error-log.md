# Error log

What went wrong in the pilots, who found it, and what was done. Kept because the report must not repeat these, and because some of them are good material for the limitations section.

The checks were made in two rounds by agents that ran the code on cases with a known answer, following `.claude/agents/pilot-tester.md`. They are AI too, so this list is not a guarantee.

## Errors that changed a conclusion

| Idea | What was wrong | Found by | What was done |
|---|---|---|---|
| 1 | "The League filter misses most real threats." The two filters were compared at different alarm levels. | the assistant, after the debate | Compared at equal false alarms. The claim was withdrawn. |
| 1 | The first pairs could be solved by the word "you" alone. | methods auditor | New groups with "him" and "you" on both sides. |
| 1 | The new groups can be solved partly by the ending alone ("at the school"). | tester 3 | Added two controls: ending only, and a harmless verb. |
| 1 | Adding up "him" and "you" together punished filters that react to "you". | tester 3 | Measured separately, then averaged. |
| 1 | The published League filter chose its settings on the test messages. | the assistant, reading the authors' script | Trained again with whole matches kept apart. |
| 3 | A wrong count, and an explanation that the data does not support. Nine of the ten attacks say "you". | tester 2 | Report corrected. New rule for the pairs. |
| 4 | "0.82 in an American voice, 0.41 in a Portuguese voice." Each voice came from a different engine. | the debate | New test with one engine. No clear average gap. |
| 4 | "The gap is zero" and "the filter only hears bad words" were too strong. | tester 3 | Report corrected. Contractions no longer count as misheard words. |
| 5 | "Random mistakes cost almost nothing." True for AUC, false at the usual alarm line. | tester 1 | Added a comparison where every version flags the same number of plays. |
| 5 | The first pilot identified games by a column that is empty in five seasons. | the assistant | Another column is used, and the old numbers are withdrawn. |
| 6 | With four names per group, one unusual name can create a group effect. | the assistant and tester 2 | New test with 20 names per group, chosen by a rule. |
| 6 | Some descriptions gave the verdict away. | tester 2 | Stricter word filter. Everything was run again. |
| 6 | "Leaving the name out of the question removes the effect." | second run | True for one model only. In the other it is smaller but still there. |
| 8 | "The support is blamed in 81% of defeats." It also comes last in 78% of wins. | tester 1 | Added the check on winning teams. The meaning changed. |
| 8 | The noise level was too high, because two retrained models were compared with each other. | tester 1 | Each one is now compared with the original. |

## Second round: checking the fixes and the plans

| Idea | What was wrong | Found by | What was done |
|---|---|---|---|
| 5 | "The cleaning tool fails because travels are rarely called." Without travels the gap is the same. | tester 4 | New explanation, with checks saved in the results file. |
| 5 | The whole gap was blamed on the tool. Even a tool trained on the verdicts finds these plays harder. | tester 4 | Both reasons are now reported. |
| 5 | "81% right" came mostly from call types that are nearly always violations. | tester 4 | Reported without those types too (42% against 15%). |
| 4 | "The gaps in single phrases cancel out." One phrase produces the whole average. | tester 4 | Corrected, with the test repeated without it. |
| 8 | "The tool is not blaming anyone" is true for one of the two models. | tester 4, plan checker | The model is named in every sentence. |
| 6 | "In both models" is true only when the question names the player. | plan checker | Said in the summary. |
| 6 | "The call often changes" left out that it also changes between two invented names. | plan checker | Table with both groups. |
| 1, 6 | The date to give up was 28 December, too late to change idea. | plan checker | Decision on 24 December, with an early check. |
| 6 | The plan started with reading plays, but no list without verdicts existed. | plan checker | `pilot/referees/choose_plays.py` makes it. |
| all | Public files described other students' proposals. | plan checker | Moved to the private notes. |

| 5 | "Inside a call type, something in the plays hides the referees' mistakes." Fouls made on purpose and the learned habit explain most of it. | tester 5 | Three parts are now measured separately. |
| 6 | One pilot play had a misspelled name, so another player made the contact. It produced all of the "real fouls forgiven" by one model. | tester 5 | Left out. New rule against plays that mention other people. |
| 6 | The lean towards stars was presented as if it changed many calls. | rubric reviewer, tester 5 | Wrong calls are now counted, and the effect on ordinary plays is small. |
| 5, 6 | Changing idea in the middle had no dates, and idea 5 had no list of plays. | plan checker | Dates and lists added. |
| 1 | "No study was found that measures both sides before and after League training." A public student project does part of it. | novelty agent, after the author's new question | Corrected on the idea page and in the shortlist. |
| 1 | Dividing by the spread of the scores made unchanged words look as if they fell. | critic of the methods | Places from 0 to 100 are used, checked on four invented cases. |

## Smaller errors

- The 12 real speakers have five language backgrounds, not six (idea 4).
- Harassment and profanity scores were mixed in one row of a table (idea 4). For the same f-word phrase, harassment is 0.92 in the American voice and 0.47 in the Portuguese one, and profanity is 0.47 and 0.70.
- Names ending in "s" produced "Stephen Curry' arm" (idea 6).
- The language model sometimes answered in bold or with an explanation, so the answer could not be read (ideas 3 and 6).
- The name rule left out LeBron James and let in a coach. Seen before anything was run (idea 6).
- 2,489 plays without a final decision were dropped without saying so (idea 5).

## Still open

- Idea 4: single phrases differ a little between accents. Noticed after seeing the data.
- Idea 5: the official cleaning tool (cleanlab) was not run, only a simple version.
- Idea 6: the wording still gives the verdict away (AUC 0.93 with a simple word count). Only a referee reading each play can choose better ones.
- All practice sentences were written by the AI assistant.

## Third round: the training with different amounts of chat (22 December)

Two agents checked `pilot/chat/amount.py` before it was run again: `experiment-auditor` read the design, `pilot-tester` ran the code. They found no leak between training and test, and the loss, the subsets and the counts are correct. The conclusions were not safe.

| What was wrong | Found by | What was done |
|---|---|---|
| "With 100 messages the training did not help." It did, after 8 steps. The code first looked at step 32, when it was already worse, and kept the original filter. | tester | Measured at steps 0, 4, 8, 16, 32, 64 and 128. |
| Each size stopped at a different step (0, 32, 128), so the number of steps changed together with the number of messages. | both | Every size gets the same 128 steps. Nothing depends on when to stop. |
| "Kill loses its weight." With 500 messages the other words lost the same share, so it was the whole sentence. | both | The other words and plain insults are reported next to the verb. |
| The hypothesis "threats stop being flagged when game talk does" is true or false depending on the alarm line. | auditor | The main measure is now how often a threat scores above game talk, which needs no line. |
| The learning rate was planned for 500 steps, but the runs stopped much earlier. | auditor | Planned for the 128 steps, with a short warm-up. |
| Scores were not saved and the filter was deleted, so nothing could be measured again. | auditor | The score of every message at every step is saved. |
| The first runs used a new output layer and slightly different messages. | tester | Those results were deleted. Only the original output is trained. |
| "Up to 9,000 messages." The training part has 7,981. | the assistant | Corrected in the proposal. |
| The first of the 128 steps had a learning rate of zero, so it changed nothing. Found when the new version was checked. | tester | The schedule now starts one step later. |

## Fourth round: the results of the rehearsal and the script for the night (23 December)

`experiment-auditor` recalculated every number from the saved scores. The table and the intervals are correct. These things were not:

| What was wrong | What was done |
|---|---|
| The script for the night never read the author's pairs. It would have trained 30 filters, measured the practice sentences and deleted the filters. | It now has a "study" mode with its own results folder. |
| One badly written sentence would have lost a finished training and stopped the night. | The sentences are checked before training, the scores are saved first, and a training that fails twice is skipped. |
| "The violent verb loses weight while plain insults keep theirs" left out that the other words fall too, and insults change as well. | All of them are in the table. |
| "Hardly moves" was too strong for the threat number, because the data allow a rise of up to about 0.09. | "No clear change". |
| One 95% interval per size does not cover a claim about "some size". | A wider interval, for six chances. |
| The fall in flagged threats at the usual line was not mentioned. | Added. |
| Two queues at the same time would have used the same folder. | Only one can run. |

## Fifth round: training before the sentences exist (28 December)

`pilot-tester` ran the new code twice and `plan-checker` read the plan. The new way of training gives the same filters as the old one, byte for byte in a short run. These things were wrong:

| What was wrong | What was done |
|---|---|
| "With 40 pairs the study can only find rises of 0.06 to 0.10." That was the uncertainty of 20 groups. | With 40 pairs it is about 0.04 to 0.06 (`pilot/chat/how_sure.py`). |
| The rules for the three answers did not say which interval to use, and it changed the answer. | The wide one for "at some size", the usual 95% for "at every size". |
| If a sentence changed after the scoring, the report mixed new sentences with old scores, without an error. | The program stops. |
| A hidden threat in the final table would have entered the main number. | It is measured apart. |
| Repeated pairs, equal sides or missing numbers in the final table were accepted. | Checked before the scoring. |
| One damaged filter stopped the scoring of all the others. | It is named, and the others go on. |
| The second player was asked "game or threat?", but a threat can be in game language (found by the author). | The question is now "is it a threat to the real person?". |

## Sixth round: the record of the training and the published filter (28 December)

`pilot-tester` checked the new record of each training, the comparison with the published League filter and the new texts. It found no wrong result. These things were wrong:

| What was wrong | What was done |
|---|---|
| The warning "not all trainings have the same code" missed a real change and appeared for changes that do not matter. | It compares the fingerprints of the three files that train. |
| A problem in the table of trainings would have made a good training look failed. | The training is saved first, and the table cannot stop it. |
| "109,487,366 weights" counted 512 position numbers that are not trained. | 109,486,854. |
| "The authors' goal was to find toxic players." Their goal is to detect toxic messages during a match. | Corrected. |
| The text did not say that the authors report small differences between their two versions. | It says so, and that the tables show the same numbers. |
| "The comparison on the 264 new messages is fair." The published filter still has two small advantages there. | They are named. |
| The extra test compared filters that had seen different shares of toxic messages. | Both groups get the same share. |

## Seventh round: the plan and the programs for the night (29 December)

`plan-checker` read the [night plan](night-plan.md) and `pilot-tester` ran the whole chain with invented answers and a false filter. They found no wrong number. These things were wrong:

| What was wrong | What was done |
|---|---|
| The answer did not say what the control with "meet" shows, so "both numbers rise" could claim too much. | The control always comes with the answer. |
| A rise can be certain and smaller than the margin, and the text did not say it. | It says both. The three answers did not change. |
| A message without a clue was compared with the sides of its pair even if that pair left the test. | Only pairs that stay are used. |
| A change in the messages outside the main test after the scoring was not noticed. | The program stops, and later threats are marked. |
| A file of answers with a wrong name was left out without a word. | The program stops and names it. |
| The minimum of 20 pairs was only written in the plan. | The program stops. |
| Two versions with "he" did not have the simple form of the verb ("dies", "chokes"), and in one "dont worry" changed the meaning. | Three versions were written again. |
| `published.py league` would have replaced a result of the rehearsal that the report uses. | It writes in the folder of the study. |
| Windows may restart alone between 6:00 and 12:00. | The author pauses the updates. |
| The plan said that the sentences are final only after the training, and that is no longer true. | The right reason is there: the program that trains never opens them. |

The same agents checked the corrections. Most were right, and these were not:

| What was wrong | What was done |
|---|---|
| If only the threats rise and not League chat, the text about "meet" said "no rise to explain". | It says that only the threats rise, and compares that rise with "meet". |
| The text about "meet" named sizes where nothing had risen. | It names only the sizes with a rise. |
| If the program stopped with too few pairs, an older final table stayed there and could be scored. | The older table is removed first. |
| A change after the scoring was found by the date of the file. The same text saved again stopped the program, and a changed text with an old date did not. | It compares fingerprints of the texts. |
| A threat sent after the results had one mark for the whole file, and the table did not show it. | It goes in its own file, and the table says "chosen after the results". |
| If the first training is different from the rehearsal, the plan did not say what to do next. | Stop, write it down, and wait for the author. |

## Eighth round: the inputs of the author, the extra analyses and the first draft (29 December, before any score)

| What was wrong | Who found it | What was done |
|---|---|---|
| Analysis 8 put the 10 messages that divided the people in one group, but 5 are game sentences and 5 are threats. Even a filter that never hesitates would look unsure. | `pilot-tester` | Each half is compared with the agreed messages of its own side. |
| `secondary.py` ran with missing trainings, with scores of other sentences, and without the word "kept". | `pilot-tester` | It stops in all three cases. |
| In the positive control, the intervals of the levels were too high (the right value was inside only 77% to 87% of them). The effects were right. | `pilot-tester` | The levels are shown without an interval. Conclusions come only from the effects. |
| The draft said that earlier work looks at the filter only before and after the training. ToxBuster shows a curve by number of messages, for toxic chat in general. | `plan-checker` | The text says it, and claims only what we did not find. |
| The draft hid that the assistant wrote the second version of each pair, half of the 124 main sentences. | `rubric-reviewer`, `plan-checker` | It is in the method and in the acknowledgements. |
| The draft said that the rules came before the scores, but not that a rehearsal came before the rules. | both | It says so. |
| The plan and the template still said that a rise with "meet" means that the filter learned "house", a word that appears once in the training. | `plan-checker` | They say only that the rise does not come from the violent verb. |
| A command of the draft had the name of a command that REVTeX already has, so it would not compile. | `plan-checker` | New name. |
| The author was told that 372 messages have "him". That is "he", "him", "his", "she" and "her" together. "Him" is in 91. | an agent | Corrected in the plan and in the night report. |

## Ninth round: the trainings, the answer and the results section (29 December, after the scoring)

No mistake changed the answer. Three agents calculated the scores, the AUCs, the intervals and the weights again with their own code.

| What was wrong | Who found it | What was done |
|---|---|---|
| The tables showed only the usual intervals, and four of six suggest that the threats fall. With the correction for six amounts none does. | `experiment-auditor` | The tables have both intervals, and the text says "suggested, not proven". |
| 53 of 62 threats was written as 86%. It is 85%. The program rounded a rounded number. | `plan-checker` | The percentages come from the counts. Also 55% and not 56%, at the 5% line. |
| "Close to a coin toss" is true only when a threat is compared with the game sentences of all pairs. Against its own pair, it wins 76% of the time before and 64% after. | `rubric-reviewer` | Both numbers are in the report. The second is marked as added after the results. At first the text gave it only for 7,981 messages, the one size where the fall is not clear. `plan-checker` found it, and the text now says what happens at the six sizes. |
| With 125 and 250 messages the filter overfits, and 473 test messages have a near copy in the training. The report did not say it. | `experiment-auditor` | Both are declared, with the size of the effect (`results/study/training_check.json`). |
| The caption of Figure 2 said that the scores get closer together with more messages. With 125 to 500 they spread more. | `rubric-reviewer` | Corrected. |
| "Luck matters with little chat" was not supported: the five trainings with 7,981 messages read the same messages, so they agree more by design. | both | The numbers are in the appendix, with that reason. |
| Some analyses of the plan had no result in the report. | `plan-checker` | They are in the results or in the appendix. |
| The weights of the original filter were not saved for each sentence. | `experiment-auditor` | `results/study/kept/base_push.csv`. The values are the same. |
| The README could not be followed in a new copy of the repository: finished trainings and scores are in git, so some steps stopped or were skipped. | `plan-checker` | It says which folder to move first, and what works without the filters. |
| 52 of the 124 sentences have more than 9 words, so their Shapley values are approximate. The report did not say it. | `pilot-tester` | It says so. |

## Tenth round: the extra test (29 December, 21:50)

The numbers were calculated by two programs and are the same. `experiment-auditor` found no leakage of verbs, pairs, sentences or matches. It asked for more careful words:

| What was wrong in the first text | What was done |
|---|---|
| "Shared words explain a part of the rise." The difference between the 13 and the 18 threats is not certain. | "May explain." |
| "The League chat simply does not have these examples", as the reason. The reason was not tested. | "A possible reason." |
| "The League AUC falls." It is lower only against the comparison training. Against the start (0.937) it does not fall. | "Lower than without them." |
| The pair sentences are read about five times, and the League messages of the comparison mostly once. The report did not say it. | It is in the appendix. |
| The rise shows that the test can see a large change, not a small one. | The report says so. |

## Eleventh round: the comparison with the published filter (29 December, 23:50)

The author asked why the filter of the authors of the data is better. `experiment-auditor` calculated the numbers again with its own code. No number was wrong, but the explanation was too strong:

| What was wrong in the first text | What was done |
|---|---|
| The night report showed the published filter only in the sentence where it does best, so it looked better at threats. Found by the author's question. | The section compares both filters on all the pairs. |
| "The longer training or the new output" explains the gap. The learning rate and the choice of the best epoch are different too. | It says "the way of training", with the four parts. |
| "Not the extra messages" rests on 264 messages. | "Seem to add little", with the intervals. |
| "The same learning rate" is true only for the highest value, and the table did not have the line to flag a message. | Both are in the table. |

## Twelfth round: the extra trainings and the false positives (30 December, 0:30 to 2:00)

| What was wrong | Found by | What was done |
|---|---|---|
| The longer training looked for its best moment only from step 32 on, so it could miss an earlier one. | `experiment-auditor`, before the training | It looks from step 16. |
| The strict line comes from about 15 messages, and the interval of the recall treated it as fixed: 0.316 to 0.441 for the gain (0.377). | `experiment-auditor` | The validation matches are drawn again too. The interval is 0.232 to 0.459. The author was told. |
| `recipe.py score` would read the filters from the wrong folder. | an agent, reading the code | It is corrected after the last training, because the code is not touched while it trains. |

## Thirteenth round: the first full draft of the report (30 December, 3:00)

**A program that stopped without an error.** From 1:54 the Python of the Microsoft Store did not start any more. The queue looked alive and did nothing, so 1 hour and 20 minutes of training were lost. The project now uses the Python of uv, with the same versions of all the libraries. Eight training steps gave the same losses and exactly the same filter as before, so the trainings that were finished stay.

Two agents read the draft. `experiment-auditor` calculated every number again with its own code: all were right, but some sentences said more than the numbers. `rubric-reviewer` read it like the professor.

| What was wrong in the draft | Found by | What was done |
|---|---|---|
| "A stricter line for the original filter is not a solution either." True only at the 1% line. At 5% the original filter flags more threats (79% against 55%). | `experiment-auditor` | The report compares both filters at the same line, and says what the training really adds: the insults (59% against 21%). |
| "About 60 wrong flags avoided for each missed threat" was shown as something that the training gives. A stricter line alone gives 54 to 169. | `experiment-auditor` | Both numbers are together. |
| "With 'meet' no fall is shown. This points to a real loss." The difference between the two falls was never tested. It is not shown at any amount, and with all the chat the falls are equal. | both | The difference is in `secondary.json`, and the text says that we cannot say it comes from the verb. |
| The explanation "'Kill' means harmless is right in 105 of 112" does not fit 125 messages, where only one to three have the word. | `rubric-reviewer` | A new analysis (`where_it_falls.py`). Its first explanation was also wrong, see the next round. |
| The rehearsal gave a rise for the threats (0.593 to 0.633) and the main text did not say it. | `rubric-reviewer` | It is in the results. |
| The threats rise from 64% to 83% above the real messages with "kill", and this was only in the appendix. | `rubric-reviewer` | It is in the main text, with the reason why it is not a success: the game sentences rise as much. |
| "Only one message mentions real life." It is the only one with the words "irl" or "real life", but two others are about killing somebody's mother. | `experiment-auditor` | Corrected. The seven toxic messages with "kill" are in `training_facts.json`. |
| 160 of the 175 messages with "kill" and "bomb in none" were right, but in no results file. | the check of the project's rule | `training_facts.py` counts them. |
| 0.542 was shown as the start of the filter with pairs. It is the comparison training. | `experiment-auditor` | "In their place." |
| The advice "use something else for threats" goes against our own result: the output "threat" of Toxic-BERT gets 0.58. | `rubric-reviewer` | The advice is to put examples of the difference in the training, with its cost (a third of the game sentences flagged). |

## Fourteenth round: the second draft (30 December, 3:45)

Three agents read the corrected draft: one like the professor, one that calculated the new numbers again, and one like a classmate who does not know the project. No number was wrong.

| What was wrong in the draft | Found by | What was done |
|---|---|---|
| "With little chat the filter gets lower for everything." False: with 125 messages our sentences fall like the harmless messages, but the toxic ones do not fall. | `experiment-auditor` | The League messages are in the analysis, and the text compares our sentences with them. |
| "'Kill' means harmless" as the only reason. Five of the 13 verbs are never in the training, and they lose two thirds of their weight too. | `experiment-auditor` | The report says that it cannot be the whole reason. |
| The draft said in the name of the author that "a player knows" that "gg we ll bomb ur base" is a threat. The author labelled it as game talk, and wrote the comment only after the results. | `rubric-reviewer` | The text says both things: first game talk, then a doubt. |
| "Real chat is harder than this test." True for people. For the filter it is the opposite: our game sentences score above real game talk 80% of the time, and against real game talk the threats do rise (64% to 83%). | `rubric-reviewer` | It is in the limits: the answer is about sentences like ours. |
| The stricter line "gives 54 to 169". The 169 avoids few wrong flags and rests on four threats. | `experiment-auditor` | The text gives the 54, the case that can be compared, and the appendix the rest. |
| "60 wrong flags for one more threat" without its condition (one threat for every 1,000 harmless messages). | both | The condition is there, and what happens with one in 4,000 (about 240). |
| Two filters "treat threats very differently". Their AUCs on the pairs are almost equal. One only flags more violent sentences. | `rubric-reviewer` | New title and new text. |
| Three numbers were added after the results and not marked. | `experiment-auditor` | Marked. |
| Terms that were never explained: log-odds, nested, the usual line, corrected for six amounts. | the "classmate" | Explained in a few words. |
| Both the rehearsal and the final pairs start at 0.593. Is it an error? | the "classmate" | No: 0.5925 with 20 pairs and 0.5931 with 31 other pairs. The report says that it is by chance. |

## Fifteenth round: the trainings like the authors of the data (30 December, 6:00)

`experiment-auditor` checked the 15 new trainings with its own code. The comparison is fair and every number was right. The two versions of Python make no visible difference. The problems were in the words:

| What was wrong in the draft | Found by | What was done |
|---|---|---|
| "The other words lose as much as the verb, and 'address' and 'house' are among them." False: "address" already lowered the score before the training. What changes is the game side: "lane" stops lowering the score. | `experiment-auditor` | New program, `words_that_differ.py`, and new text in the discussion. |
| The new way flags 18% of the threats at 0.5 and not 6%, and this was only in the appendix. It is also an average of very different filters (6% to 29%). | `experiment-auditor` | It is in the results, and the appendix has the range. |
| "With all the chat the filters agree, because they read the same messages." The filters trained like the authors also read the same messages, and disagree about 29% of the threats, not 8%. | `experiment-auditor` | Corrected in both places. The count is in `recipe.json`. |
| "It cannot be the whole reason: five verbs are in no training message." Too strong: a filter can carry what it learns to similar verbs. They also lose less than the others (66% against 75%). | `experiment-auditor` | The text gives both numbers and does not decide. |
| "The threat AUC is lower again." With all the chat the interval touches zero. | `experiment-auditor` | "Does not rise." |
| "I expected a better League filter", in the name of the author. The author wrote that it *needs to be* a good one. | `experiment-auditor` | "I did not expect it to be better at threats." The author has to confirm it. |
| "We never use the test set for a choice." The three amounts of the new trainings were chosen after the results. | `experiment-auditor` | The sentence is only about the filter of the main study, and the appendix says how the amounts were chosen. |
| "Our sentences fall like the harmless messages" with 125 messages. Only on average: from 0.7 to 4.2 in the five trainings. | `experiment-auditor` | The range is in the text. |

## Sixteenth round: the longer trainings and the hidden words (30 December, 11:35)

`experiment-auditor` loaded three of the new filters by itself, scored the sentences again, and calculated all the new numbers with its own code. No number was wrong, the right filters were read, and nothing leaks from the test. The problems were in the words again:

| What was wrong in the draft | Found by | What was done |
|---|---|---|
| The report said that no fall of the threats is certain "after a correction for six cases". With the correction of our plan, for three amounts, one of them is certain (longer training, all the chat: -0.144 to -0.003). The report did not show it. | `experiment-auditor` | The appendix gives both corrections. |
| "The filter read 'lane' in 73 messages" suggested that words change because the filter reads them. The words that it read more often did not change more, and "cds", which is in no training message, changed more than "lane". | `experiment-auditor` | The discussion says that we do not know why the game side changed. The correlation is now in `words_that_differ.json`. |
| The two sides are pushed apart less (0.39 to 0.13), but all the scores get closer together, and this alone gives 0.25. | `experiment-auditor` | It is in the discussion, and in the program. |
| "With less chat, neither way is better" did not say that the longer training is a little worse there (0.009), and that its kept filters have fewer steps than the ones of the main study. | `experiment-auditor` | Both are in the text. |
| "Enough for almost all of the gain." It is 0.022 of 0.025. | `experiment-auditor` | "Enough for most of the gain", and only with all the chat. |
| "The separation of the two sides is almost the same" sounds like a proof that they are equal. | `experiment-auditor` | "We see no difference." |
| A command had `python3` in it, the Python of the Microsoft Store, and it stopped for 7 minutes without an error. | the timeout | Stopped and started again with the Python of the project. No result was affected. |

## Seventeenth round: the whole draft is graded (30 December, evening)

Two readings with the rubric, one by a first-time reader and two by `experiment-auditor`. All the flaws, the grade and who corrects what are in [draft-review.md](draft-review.md). The mistakes of our own work:

| What was wrong | Found by | What was done |
|---|---|---|
| The headline "85% to 6%" compared a loose filter with a strict one. | `experiment-auditor` | The headline is the comparison at the 5% threshold. The part that is only strictness is calculated (`review_checks.json`). |
| The extra test was compared only with the filters without pairs, not with the original filter. | `experiment-auditor` | Calculated: 0.615 against 0.757. |
| The corrected draft said that with pairs the filter "gets better at both". The rise is mostly in the 18 threats that share a word with the learned pairs. For the other 13 it is not certain. | both, in the second reading | The split against the original filter is in `review_checks.py`, and the limit is in the abstract. |
| "25 pairs did what thousands of messages did not." No filter was trained with pairs alone. | `experiment-auditor` | Removed. |
| The new figure of the words used the pair with the largest reversal of the test, and the text built an explanation on it ("address" lowers the score). | both | Now a typical pair, chosen because its scores are the closest to the medians. |
| The new draft lost planned results: the weak sign at 250 and 500 messages, the correction for three amounts, the cost of the pairs, the divided threats. | `experiment-auditor` | They are back. |
| The research question had changed from "stop reacting" to "react less". | `experiment-auditor` | The words of the plan are back. |
