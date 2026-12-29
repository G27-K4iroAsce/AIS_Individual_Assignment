# The plan for the night

Written on 29 December 2026, at the author's request: every step after the training, who does it, with which skill, and which agent checks it. The rules of the study are in the [experiment plan](experiment-plan.md). This page only says how to follow them without the author.

**In one example.** The program says "answer 2: no useful sweet spot". The `experiment-auditor` agent then calculates that answer again from the saved scores, with its own code. If both agree, the step is finished and saved. If they don't, nothing continues until we know why.

## What the author gives before sleeping

| | What | Time | If it is missing |
|---|---|---|---|
| 1 | **Your own quiz**, before you look at your friends' answers: open `data/chat/league_messages.html`, choose "All 88 messages", then the last 7, and copy the text | about 10 minutes | the scoring waits |
| 2 | **The answers of the two friends**, the whole text that the page copies | | the scoring waits |
| 3 | **Yes or corrections to the "you" and "him" versions**, in `data/chat/other_versions.csv` | about 5 minutes | the scoring waits |
| 4 | **The margin:** the smallest rise that would matter to a studio. The auditor recommends 0.10 | one number | the scoring waits |
| 5 | **Pause the Windows updates** for one week (Settings, Windows Update, Pause updates). Windows may restart alone between 6:00 and 12:00, when the last trainings and the scoring run | one minute | a restart stops the work until you write "continue" |
| 6 | "Start the training", with League, Roblox, Discord and the browser closed, the computer plugged in and this app open | | nothing starts |

**If only "start the training" is given,** the training runs, and the assistant does steps 1 to 5. Steps A to C are done when the author wakes up and sends the rest, and steps 6 to 12 come after them. This loses no training, because the filters do not need the sentences.

**More threats in game words** can be sent until the scoring starts. The ones that come later go in another file, `data/chat/threats_after_results.csv`, and every table marks them as "chosen after the results", because someone could choose them to fit the result.

## Before the training starts, with the author awake

A mistake here can still be asked about, so these are not left for the night.

| Step | What the assistant does | Skill | Agent that checks |
|---|---|---|---|
| A | Saves the answers as `author.txt`, `friend_1.txt` and `friend_2.txt` in `data/chat/answers/`. Runs `my_pairs.py compare`. Shows which pairs leave, and why | `controlled-experiment` | `experiment-auditor`: count the votes again from the texts, without the program |
| B | Applies the corrections to the versions, runs `my_pairs.py final` and `amount.py check study` | `controlled-experiment` | `plan-checker`: read every row of `pairs_final.csv`. Do both versions of a pair mean the same, and does the game side change in the same way as the threat side? |
| C | Writes the margin in `data/chat/margin.txt` and in the experiment plan | none | none, it is the author's number |
| D | Checks that at least 4.3 GB of memory and 9 GB of disk are free, saves the files of these steps in git, by name (never the author's own files `accepted-pairs.md`, `review-pairs.html` and `results/pilot/chat/example_pairs.txt`), keeps the computer awake and starts the training | `controlled-experiment` | none |

**If fewer than 20 main pairs stay, the sentences are not scored,** and the program does not write the final table (it also removes an older one). With 20 to 29 they are, and the report says that the answer is less certain. The training starts in both cases. With fewer than 20, the night has only steps 1 to 5 and 12, and the author decides in the morning if new pairs are written.

## While the training runs, about 5 hours

```powershell
uv run python pilot/chat/amount_queue.py keep 0,1,2,3,4
```

**These files do not change until the 30 trainings are finished,** because every training reads them again:

- the programs `amount.py`, `amount_queue.py`, `retrain.py`, `analyse.py`, `explain.py`, `word_change.py` and `my_pairs.py`, and the libraries (`pyproject.toml`, `uv.lock`);
- the data `data/raw/l2dtnh/`, the original filter `models/toxic-bert/` and `pilot/chat/insults_control.csv`.

After the trainings, a program changes only to fix a proven mistake. **The sentences do not change after the scoring starts:** `pairs_final.csv`, `to_write.csv`, `other_versions.csv`, `no_clue.csv`, `later_threats.csv` and `example_pairs.csv`. `my_pairs.py final` saves the fingerprints of the four files that the author wrote or approved in `data/chat/fixed_files.json`, so if the author sends a threat before the scoring, that command runs again.

No agent loads a filter while a training runs, because the memory is only enough for one. **No agent gives the author's sentences to any filter before step 6.**

| Step | What the assistant does | Skill | Agent that checks | What the agent looks for |
|---|---|---|---|---|
| 1 | After the first training (about 10 minutes), `amount.py repeat`. It must say "the same" as the rehearsal. If it says "DIFFERENT", the assistant stops the queue and its running training at once, writes down the difference, looks for the reason without starting another training, does steps 2 to 4, and waits for the author. Again after the sixth (about 1 hour), when all six of the rehearsal can be compared | `controlled-experiment` | none, the program compares every score | |
| 2 | Opens the pages of the references that are still missing: HateCheck, contrast sets, World of Tanks, Shapley values, Fleiss' kappa. Writes them in `docs/sources.md` | `ecc:scientific-thinking-literature-review` | `web-fetch` | does each page exist, with these authors, year and title, and does it say what we cite it for? |
| 3 | Writes the method and the related work in LaTeX, in the course's format (`report/main.tex`), from `report/training.md` and the experiment plan | `report-writing` | `rubric-reviewer`, in report mode | what would the professor not understand or ask about? What is missing from the method? |
| 4 | Corrects the text with what the agent found | `report-writing` | `plan-checker` | every number in the text against its file in `results/` |

## After the training, in this order

Each step starts only when the one before it is checked and saved in git. The author's name is the only one in the commits, and nothing is pushed.

| Step | What the assistant does | Skill | Agent that checks | What the agent looks for |
|---|---|---|---|---|
| 5 | **Are the trainings good?** 30 finished, one recipe in `record.md`, and `amount.py repeat` says "the same" for the six of the rehearsal | `controlled-experiment` | `experiment-auditor` | did every training use the right number of messages? Is each small set inside the larger ones? Did the error go down? Is there any test message in the training? This step does not need the sentences |
| 6 | **The scores:** `amount.py score study`. Scores first (minutes), then the weights of the words (almost 2 hours). From here on, no sentence and no rule changes | `controlled-experiment` | `pilot-tester`, after the weights are finished | choose 10 sentences, score them again with the kept filters, and compare with the saved scores |
| 7 | **The answer:** `amount.py report study kept`, then `study_output.py` | `controlled-experiment` | `experiment-auditor` | calculate again, with its own code and from the saved scores: the two AUCs, the change and its interval at every size, and which of the three answers it is. **What does the control with "meet" say?** It decides what a rise means |
| 8 | **The published filter:** `published.py study` and `published.py league`, then `study_output.py` again | `controlled-experiment` | `experiment-auditor`, the same one as in step 7 | same sentences as ours? Is it presented only as a comparison? |
| 9 | **The examples:** `extra_messages.py study` (the 7 messages without a clue and the author's threats in game words), then `study_output.py` again, so that they enter the tables | `controlled-experiment` | `pilot-tester`, the same one as in step 6 | calculate three messages again, with its own code. Did any of them enter the main number? |
| 9b | **The secondary analyses:** `all_scores.py study` (every written pair, about 30 minutes), then `secondary.py study kept`. They were declared in the [plan](experiment-plan.md#secondary-analyses-written-before-any-score) before any score, and never change the answer | `controlled-experiment` | `experiment-auditor`, the same one as in step 7 | calculate two of them again with its own code. Does "final pairs" give the main number of step 7? |
| 9c | **The positive control:** `pairs_training.py study train 0,1,2,3,4`, 50 short trainings. It only saves scores. The result stays closed until the author writes a prediction. If there is no time before 16:00, it continues after | `controlled-experiment` | `pilot-tester` tested the program before the scoring | nothing here shows a result |
| 10 | **The figures and tables:** look at them in the size of the report, and in black and white | `dataviz` | `experiment-auditor`, a new one | does each point and interval have the value of the results file? Could a figure make someone believe more than the numbers say? |
| 11 | **The results section,** only what was found, without explaining why. The discussion stays empty, because it is the author's | `report-writing` | `rubric-reviewer`, in report mode, and `plan-checker` for the numbers | does any sentence say more than its interval allows? Are bad or strange results also there? |
| 12 | **The morning report,** `docs/night-report.md` | none | `plan-checker` | is it clear for someone who has just woken up? Does every number match its file? |

**What the morning report has:** the answer in one sentence, together with what the control with "meet" says, the two figures, the pairs that left the test, the three strangest results, what went wrong and how it was fixed, what the agents suggest, and the discussion questions of [the template](../report/template.html) with the real numbers next to them.

**Added on 29 December, before any score:** step 7 also gives the number for "you" alone and the answer with the second margin (0.05). Both are secondary, and the rules are in the [experiment plan](experiment-plan.md#three-possible-answers-fixed-before-any-score-is-seen), after the margin.

## What every agent is asked

1. **What is wrong?** With the proof: the file, the line, the expected value and the value found.
2. **What could be better?** And would it change a rule, a sentence or a number?

Every agent also gets the folder for its temporary files, and the order not to change the repository and not to push. An agent never checks something that it wrote.

**What happens with the answers**

| What the agent found | What the assistant does |
|---|---|
| A mistake in a program or a text | fixes it, runs the step again, and the same agent checks again. After two failed attempts the step stops, and the problem goes to the morning report |
| An improvement of a text, a figure or a table | does it, if no number changes |
| An improvement that changes a rule, a sentence, the margin or how something is measured | **does not do it.** After the scores are known, that would be choosing the rules after seeing the result. It goes to the morning report, for the author, and at most as an extra analysis with that name |
| A mistake found after the scoring that changes a number | fixes it, keeps the old results in another folder, and writes in `docs/error-log.md` what changed and why. The report says it too |

## If something goes wrong

| Problem | What happens |
|---|---|
| The author plays League during the night | the queue stops alone when a match starts, and continues after it. It does not notice Roblox or other games |
| League or too little memory during the scoring | the scoring does not wait like the queue does. If a filter fails, it is skipped and named, and the same command repeats only that one |
| Too little memory | the queue waits. If it waits more than 30 minutes, the assistant writes which programs use the most, and closes none of them, because they are not its own |
| Windows restarts, or the app closes | finished trainings are saved. The same command continues where it stopped, when the author writes "continue" |
| One training fails twice | the queue goes on with the others. In step 5 it is tried once more |
| Fewer than 5 trainings for a size | the others are scored, and the morning report says that the answer is not final |
| The assistant reaches its usage limit | the training goes on, but the steps after it wait until the author writes "continue" |

## How long it takes

| Part | Time | How we know |
|---|---|---|
| 30 trainings | 4 to 5 hours | 8 to 10 minutes each in the rehearsal, with the computer free |
| Scores | some minutes | estimate |
| Weights of the words | almost 2 hours | estimate: about 33,000 short texts for each of the 30 filters. Fewer pairs make it shorter |
| Report, published filter, examples, tables | some minutes | estimate |

So the machine needs about 7 hours. The checks and texts come on top, and depend on how many problems the agents find. If the training starts at 3:30, the answer comes around 11:00 at the earliest.

## What is never done without the author

- choose the margin, or change a sentence after the scoring;
- write the discussion or say why the result happened;
- open the result of the [extra test](experiment-plan.md#extra-test-can-a-few-pairs-fix-it) (grouped 5-fold cross-validation). The trainings can run after step 9, because the author wrote on 29 December "if you see something worth exploring go for it". The program saves the scores without showing them, and stops until the prediction is in `data/chat/prediction.txt`;
- push, publish or send anything.
