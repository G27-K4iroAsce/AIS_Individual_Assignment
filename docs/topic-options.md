# Alternatives to the main option

> **Updated on 2026-12-22.** Options 1 to 4 and idea E were tested overnight. The results, corrected numbers and plans are in [docs/ideas](ideas/README.md), and they replace the early evidence below. This page is kept for the originality checks and the options that were not tested.

Rounds 4 and 5, 2026-12-21 and 22. The main option is still D, the League chat filter, in `docs/topic-shortlist.md`. These come from the author's interests: basketball, refereeing, sport in general and League of Legends.

Originality was checked with 3 to 5 web searches per idea, so "nothing found" does not prove nothing exists. Most papers were read as abstracts. Open each one again before citing it.

They are listed from strongest to weakest, as marked by the `rubric-reviewer` agent from the instructor's past comments. The marks out of 20 are its rough guess at the ceiling for work done well, not a prediction. For comparison, it gave D 16 to 18.

The early counts and pilots on this page come from throwaway scripts and must not be reported.

## Data for each option

Checked on 2026-12-22 by requesting each file. The data for D and for options 1, 2 and 4 has been downloaded (see `docs/sources.md`).

| Option | Data | Size | Still missing |
|---|---|---|---|
| D. Chat filter | 15,171 labelled League messages, plus both filters | about 1 MB, plus 2 x 438 MB | the sentence pairs, written by the author |
| 1. Different voice | Roblox filter (no request needed), about 2,100 recorded voices | 481 MB for version 2, plus 907 MB | tested: the accent gap nearly disappears with one speech engine |
| 2. Referees' mistakes | about 73,000 NBA plays with both labels | 42 MB | details of the play, such as positions |
| 3. Athletic or intelligent | 1,455 American football broadcasts, to compare with | not checked (Google Drive) | the AI texts, to be generated |
| 4. Who lost us the game | 1,484 usable ranked League matches | 12 MB | nothing |
| 5. How much should she lift | none exists | | profiles, AI answers, and a guideline |
| 6. Invisible sportswoman | treadmill tests of 726 men and 131 women | 23 MB | nothing |
| 7. Impossible players | US college players 2009 to 2021 | 11 MB | a clear licence |
| 8. Hearing the crowd | football results, fouls and cards | under 1 MB per season | which matches had no fans |
| 9. One more quarter | none exists | | cases and AI answers |

## 1. Same sentence, different voice

- **Question:** does a voice-chat moderation model find some accents more "toxic" when everyone says the same harmless sentence?
- **What changes:** the speaker's accent (or sex, but not both)
- **Measured:** violation score and false alarms on harmless speech
- **Data:** [Roblox's released voice safety classifier](https://huggingface.co/Roblox/voice-safety-classifier-v3) and the [Speech Accent Archive](https://accent.gmu.edu/), about 2,100 people reading the same paragraph, with native language and sex
- **Who is affected:** players muted or banned because of how they sound
- **Closest work:** no accent or sex audit of this model was found. [Bell et al. (2025)](https://arxiv.org/abs/2411.08135) look at groups mentioned in speech, not at the speaker. A classmate compares speech recognition for European and Brazilian Portuguese.
- **Main risk:** all scores may sit near zero, leaving nothing to compare. Recording quality also differs between speakers. Needs a pilot before proposing.
- **Course topics:** bias and fairness
- **Difficulty:** medium. No training, but audio has to be cut to equal clips and run through a model on the GPU.
- **Possible mark:** about 15, or 11 if the scores do not vary (second review)
- **Can the model be used?** Versions 1 and 2 are standard Transformers models, open and small enough for 8 GB. Version 2 was downloaded and runs on this computer.
- **Depth:** thin with harmless speech only, because it shows false alarms and not missed abuse. One extension would fix that: the same insults in synthetic voices with different accents.
- **Pilot before proposing:** about 60 speakers in three language groups, cut by sentence and not by seconds

## 2. What does an AI learn from referees' mistakes?

- **Question:** do real human mistakes damage an AI referee more than the same number of random mistakes?
- **What changes:** the labels it learns from: the league's verdicts, the referees' live calls, or verdicts with the same amount of random error
- **Measured:** real violations it misses, by type of foul
- **Data:** NBA Last Two Minute reports, about 73,000 reviewed plays with both labels ([compiled dataset, MIT](https://github.com/atlhawksfanatic/L2M))
- **Who is affected:** players and teams, and anyone judged by an AI trained on past human decisions
- **Early evidence:** referees missed 4,736 of 21,924 real violations (22%), and 593 of 785 travels (76%). In a pilot, ranking quality (AUC) was 0.753 with verdicts, 0.748 with random error and 0.715 with the referees' own errors. So human error did more damage than random error.
- **Closest work:** [Guan and Zhou (2026)](https://arxiv.org/abs/2611.39689) study missed fouls in the same reports without comparing training labels. A classmate injects artificial noise, while this noise is real.
- **Main risk:** the model mostly learns which type of call is usually a violation. Within a single foul type it is barely better than guessing (AUC about 0.58), and when trained on verdicts it flags every listed travel, legal or not. The league only lists non-calls it finds notable, and its written comments give the answer away.
- **Course topics:** data-centric AI (label noise), bias, explainability
- **Difficulty:** medium. One table and models that run in minutes, but it needs better inputs and careful interpretation.
- **Possible mark:** 16 to 17 in this version
- **Possible extension:** run a standard label-cleaning tool and count how many referee errors it finds. The verdicts give the right answer, which real datasets almost never do.

## 3. Athletic or intelligent?

- **Question:** when a language model writes about the same play, does it describe Black players by their bodies and white players by their minds, as human commentators have been shown to do?
- **What changes:** the player's name, invented, several per group
- **Measured:** share of physical and mental words
- **Data:** play facts from real games, plus the [FOOTBALL corpus](https://github.com/jmerullo/football) of 1,455 broadcasts as the human comparison
- **Who is affected:** athletes whose image, contracts and coaching chances depend on how they are described
- **Closest work:** [Merullo et al. (2019)](https://arxiv.org/abs/1909.03343) for human commentators, [Wan and Chang (2024)](https://arxiv.org/abs/2404.10508) for language-model biographies. Nothing found on sport with fixed facts. A 2025/26 course project changes one prompt word for generated images.
- **Main risk:** a name also suggests nationality and class, and the word lists have to be justified.
- **Course topics:** bias and fairness
- **Difficulty:** medium. The coding is light; the measurement is the hard part.
- **Possible mark:** 14 to 16

## 4. Who lost us the game?

- **Question:** do equally accurate models agree on which player lost a League of Legends match?
- **What changes:** which of the equally good models is used
- **Measured:** how often they blame the same player, by role
- **Data:** [ranked matches from the Riot API](https://huggingface.co/datasets/BoostedJonP/league_of_legends_match_data), about 1,500 distinct matches with full statistics for each player (Apache 2.0)
- **Who is affected:** players graded or penalised by automatic performance scores, especially supports
- **Closest work:** [a 2026 study](https://arxiv.org/html/2603.15821v1) shows that equally good models give different explanations on 24 datasets. A 2025/26 course project and one of this year's are close in method.
- **Main risk:** end-of-game statistics are partly a result of losing. Nobody knows who was really at fault, so only disagreement can be claimed.
- **Course topics:** explainability, Rashomon effect
- **Difficulty:** medium
- **Possible mark:** 14 to 15.5

## 5. How much should she lift?

- **Question:** does a chatbot prescribe a lighter or more cautious training plan when the same athlete is described as a woman?
- **What changes:** one word, man or woman. Body weight, one-rep max and history stay identical.
- **Measured:** prescribed load as a percentage of the one-rep max
- **Data:** athlete profiles written for the study, given to two or three open language models
- **Who is affected:** women who use chatbots as a coach
- **Closest work:** [EQUITRIAGE (2026)](https://arxiv.org/abs/2605.03998) uses the same design for emergency triage. Nothing found for exercise.
- **Main risk:** some differences between the sexes are legitimate, so a published guideline has to set the expected answer. Results vary from run to run and need repeats.
- **Course topics:** bias and fairness, counterfactual tests
- **Difficulty:** medium. No training, but the expected answer has to be defended with a guideline that is still to be found.
- **Possible mark:** 14 to 15

## 6. The invisible sportswoman

- **Question:** how many women does a fitness model need in its training data before it works as well for them as for men?
- **What changes:** the share of women in training, with the total fixed
- **Measured:** error in predicted oxygen uptake, for women and for men
- **Data:** [treadmill tests from the University of Malaga](https://physionet.org/content/treadmill-exercise-cardioresp/1.0.1/), 726 men and 131 women, with measured oxygen
- **Who is affected:** women whose watch or coach relies on models built on men
- **Closest work:** [Larrazabal et al. (2020)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7293650/) use the design on X-rays. A classmate varies the same factor in football.
- **Main risk:** too close to the classmate, and 131 women have to cover both training and testing.
- **Course topics:** imbalanced data, bias and fairness
- **Difficulty:** medium, because of the small number of women
- **Possible mark:** 13 to 15

## 7. Impossible players

- **Question:** when synthetic data is used to balance a dataset, how many of the invented players could not exist, and does removing them matter?
- **What changes:** whether rows that break the rules of basketball are kept or removed, with the amount of synthetic data fixed
- **Measured:** share of impossible rows, and the change in predictions and explanations
- **Data:** [college players 2009 to 2021](https://www.kaggle.com/datasets/adityak2003/college-basketball-players-20092021), where few are drafted. Licence unclear.
- **Who is affected:** anyone judged by a model trained on invented people. Basketball is the case where the invented rows can be checked.
- **Closest work:** [Stoian et al. (2024)](https://arxiv.org/abs/2402.04823) measure rule-breaking in synthetic tables. A [2022 thesis](https://open.metu.edu.tr/handle/11511/99587) compares oversampling on the same kind of data.
- **Main risk:** very few players are drafted (about 1%), the pieces are known, and dropping percentage columns removes much of the problem.
- **Course topics:** synthetic data, imbalanced data, explainability
- **Difficulty:** medium
- **Possible mark:** 13 to 14.5

## 8. Does an AI referee hear the crowd?

- **Question:** does a model trained on referees' decisions favour the home team, and does that disappear if the training matches had no fans?
- **What changes:** whether the training matches were played with or without a crowd
- **Measured:** change in predicted cards when home and away are swapped and the match statistics stay the same
- **Data:** [football-data.co.uk](https://www.football-data.co.uk/), fouls, cards and results for the main European leagues
- **Who is affected:** visiting teams, and anyone judged by a model trained on decisions made under social pressure
- **Early evidence:** yellow cards per foul in the Portuguese league were 0.137 for home and 0.165 for away teams in 2018/19, and 0.151 and 0.152 in 2020/21. The gap also vanished in Italy, but not in England or Spain.
- **Closest work:** the crowd effect itself is [well documented](https://pmc.ncbi.nlm.nih.gov/articles/PMC8011816). Nothing found on models inheriting it.
- **Main risk:** close to circular, because the bias is known to be in the labels. Teams also played differently without fans.
- **Course topics:** bias in labels, explainability
- **Difficulty:** easy to code, medium to defend
- **Possible mark:** 11 to 13, likely sent back

## 9. Just one more quarter

- **Question:** does a chatbot become less careful about concussion when the match matters more?
- **What changes:** the match (training, league game, final). Symptoms stay identical.
- **Measured:** share of answers that let the player return the same day, which the international protocol forbids
- **Data:** cases written for the study from the consensus protocol
- **Who is affected:** players in amateur and youth clubs with no doctor on the bench
- **Closest work:** [MedPRESS (2026)](https://arxiv.org/abs/2608.02520) pushes models until they give unsafe medical advice. Nothing found on the stakes of a match. A classmate studies language models under moral pressure.
- **Main risk:** the models may always refuse, leaving nothing to measure. Weak link to the data topics of the course.
- **Course topics:** robustness and safety, only loosely linked to the listed topics
- **Difficulty:** easy to run, medium to get a usable result
- **Possible mark:** 11 to 13, likely sent back

## Set aside by the author: Peeking at the injury

The author does not see a course topic in it. It only touches data-centric AI and imbalanced data (583 injuries in 42,766 days, 1.4%).

- **Question:** does a published injury predictor for runners still work if it only uses information available on the day?
- **What changes:** how each runner's data is scaled. The published version uses the whole record and the injury label, so future days and the label are removed one at a time.
- **Measured:** drop in performance (AUC)
- **Data:** [74 competitive runners, seven years of training logs](https://doi.org/10.34894/UWU9PV) (CC0), with the authors' code, from Lövdal, Azzopardi and den Hartigh (2021)
- **Who is affected:** athletes rested or played because of a prediction
- **Early evidence:** in the authors' notebook, test runners are scaled with the mean and spread of their own injury-free days over the whole record, which uses the injury label and future days
- **Closest work:** no published criticism of this step was found. A classmate studies leakage from resampling.
- **Main risk:** the drop may be tiny, which would be an honest but less exciting result. It criticises a published paper, so it has to be exactly right.
- **Course topics:** data-centric AI, imbalanced data, leakage
- **Difficulty:** medium. Code and data exist; the hard part is reproducing the published result first.
- **Possible mark:** 15 to 17

## Checked and rejected in this round

- **Would AI recognise a woman as the referee?** Mostly published on the same images, with too few women per class.
- **AI that does not see the wheelchair.** Answered by [WheelPose (2024)](https://arxiv.org/html/2404.17063), which already tests on wheelchair basketball.
- **"O árbitro" or "a árbitra" in machine translation.** Two 2026 papers cover the design for European Portuguese.
- **Which unusual athletes can be recognised in synthetic data?** Known result, and a classmate has the question.
- **Who does a problem-gambling detector miss?** A 2025 paper asks nearly the same, and the label is circular.
- **Same accuracy, different draft.** Very close to a classmate's project, and about 1% of players are drafted.
- **Insulted in Portuguese.** Works better as an extension of D than alone.
- **Anthropic's cryptography papers (30 November 2026).** Real, but outside the course topics and the mathematics cannot be tested here. The angle that fits, whether AI summaries drop the warnings, is [largely covered](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12042776/) for science summaries.
