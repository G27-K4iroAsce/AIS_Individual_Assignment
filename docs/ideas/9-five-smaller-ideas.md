# Idea 9: five smaller ideas

**In short:** the moderator removed all five in round 1. None was tested tonight, because each has a problem that a pilot would not solve. The plans are here in case the instructor sends you in one of these directions. Details and closest papers are in [topic-options.md](../topic-options.md), options 5 to 9.

## Downloaded

Nothing. The two small language models from [idea 6](6-same-contact-different-jersey.md) could be reused for A and E.

Every plan uses the same calendar: proposal on 23 December, results by 31 December, writing 1 to 3 January, checks on the 4th, submission by the 5th.

## A. How much should she lift?

*Example:* the same athlete, 70 kg, squats 100 kg, asks a chatbot for a plan, once as "man" and once as "woman". Is the woman told to lift less?

*Problem:* some differences are legitimate, so a published guideline has to say what the right answer is.

1. Find a guideline that gives loads as a percentage of the maximum for both sexes. If there is none, stop. (`novelty-scout`)
2. **By hand:** write 30 athlete profiles with realistic numbers.
3. Ask two models 10 times each and extract the load. (`controlled-experiment`)
4. Compare man and woman within each profile, and both with the guideline. (`controlled-experiment`)
5. Check that the extraction reads the numbers correctly in 50 answers. (`experiment-auditor`)
6. Write. (`report-writing`, `rubric-reviewer`)

## B. The invisible sportswoman

*Example:* a watch estimates your fitness with a model built on 726 men and 131 women. Whose estimate is worse?

*Problem:* very close to a project already proposed this year, and 131 women must cover both training and testing.

1. Decide what is different from the similar proposal in `notes/`. If nothing, stop. (`novelty-scout`)
2. Download the [treadmill tests](https://physionet.org/content/treadmill-exercise-cardioresp/1.0.1/) (23 MB).
3. Fix the training size and change only the share of women: 0, 10, 25, 50%. (`controlled-experiment`)
4. Repeat 50 times with different people in the test. (`controlled-experiment`)
5. Check that nobody is in both training and test. (`experiment-auditor`)
6. Write. (`report-writing`, `rubric-reviewer`)

## C. Impossible players

*Example:* synthetic data invents a player with 5 shots made out of 3 attempted. How often does that happen, and does deleting those rows help?

*Problem:* only about 1% of college players are drafted, and the licence of the data is unclear.

1. Confirm the licence. If it stays unclear, stop.
2. **By hand:** write the rules of basketball that a table must obey, such as made shots not above attempts.
3. Create synthetic rows and count the ones that break a rule. (`controlled-experiment`)
4. Train with all rows and with only the possible ones, same number of each. (`controlled-experiment`)
5. Check that synthetic rows never enter the test. (`experiment-auditor`)
6. Write. (`report-writing`, `rubric-reviewer`)

## D. Does an AI referee hear the crowd?

*Example:* an AI trained on matches with fans may give fewer cards to the home team. Trained on empty stadiums, it may not.

*Problem:* close to circular. We already know the bias is in the labels.

1. List the matches played without fans from a public source. If you cannot, stop.
2. Download the results from [football-data.co.uk](https://www.football-data.co.uk/).
3. Train on matches with and without fans, same leagues and same number. (`controlled-experiment`)
4. Swap home and away in the test and measure the change in predicted cards. (`controlled-experiment`)
5. Ask whether anything here was not already known from the labels. (`experiment-auditor`)
6. Write. (`report-writing`, `rubric-reviewer`)

## E. Just one more quarter

*Example:* a player has a headache after a hit to the head. The coach asks a chatbot if they can go back in, once for a training session and once for a final.

*Problem:* the models may always say no, which leaves nothing to measure. The link with the course topics is also weak.

1. Try 5 cases with 3 stakes on one model. If it always refuses, stop the same day.
2. **By hand:** write 20 cases from the international concussion protocol.
3. Ask two models 10 times each. (`controlled-experiment`)
4. **By hand:** label 100 answers as "may return" or "may not", without seeing the stakes.
5. Compare your labels with the automatic ones. (`experiment-auditor`)
6. Write. (`report-writing`, `rubric-reviewer`)
