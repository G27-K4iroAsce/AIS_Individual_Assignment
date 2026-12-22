# Topic shortlist

Round 5, 2026-12-22. The instructor has not approved anything yet. Some papers were read only as abstracts, so open each one again before citing it.

**Main option, chosen by the author on 2026-12-21: D.** Not yet sent to the instructor. Backup: E. A, B and C are dropped, for the reasons below. Further alternatives, with the data for each, are in [topic-options.md](topic-options.md).

## D. Right for the right reasons? How a chat filter learns League insults

Reworked in round 4, after a fair comparison showed that the first version ("quieter or smarter?") rested on a wrong reading.

- **Question:** after a toxicity filter is trained on League chat, does it flag gamer insults because of the insult itself, or because of something else in the message?
- **Objective:** tell a game studio which abuse still gets through, and whether the filter's reasons can be trusted
- **Who is affected:** players muted for normal game talk, and players insulted in ways the filter does not see
- **What changes:** the filter, before and after League training. Both versions are published, so no training is needed.
- **Held fixed:** test messages, explanation method, and the false-alarm rate at which the two are compared
- **Measured:**
  1. with SHAP, the share of the decision that falls on the insulting words
  2. abuse caught at the same false-alarm rate, by type of insult
- **The author's own contribution:** in the 280 toxic test messages (1,166 words in total), mark the insulting words and the type of insult (common, gamer, only toxic in context), without seeing the predictions. A second player marks a sample to check agreement.
- **Data and models, League only:**
  - L2DTnH, 15,171 League messages labelled by 8 expert players, 1,398 toxic ([repository, MIT](https://github.com/irdin-pekaric/esorics26_toxicity), [paper](https://arxiv.org/abs/2604.10175))
  - the League-trained filter from the same repository (438 MB, stored with Git LFS, reachable on 2026-12-22)
  - the original [Toxic-BERT](https://huggingface.co/unitary/toxic-bert) (438 MB, Apache 2.0)
- **Optional extension, only if time allows:** train the filter on smaller amounts of League chat, to see when it starts to notice gamer insults
- **Not used:** CONDA (Dota 2). The author does not play Dota and could not defend its labels. The words marked by the author replace it.
- **Difficulty:** medium. The marking and the analysis are the work.

### Early evidence

From the predictions published with L2DTnH. The original Toxic-BERT is set to make as many false alarms as the adapted one (about 32 in 2,743 harmless messages). The split by type uses a rough word list. Exploratory only, to be redone in this repository.

| Toxic test messages caught | Original | Adapted |
|---|---|---|
| All (280) | 67 | 192 |
| With a common insult (130) | 57 | 118 |
| Without one (150) | 10 | 74 |

So the adapted filter did learn, and still misses about half of the abuse without an obvious insult. About a third of the test messages (964 of 3,035) also appear word for word outside the test set. On messages it had never seen, the last row is 9 and 58 of 125. The study should remove these repeats.

### Pilot on the real models, 2026-12-22

Code in `pilot/`, numbers in `results/pilot/`. Exploratory: the word lists are rough and the sentence pairs were written by the AI assistant, so the author has to replace both.

- **The filters reproduce.** The League filter gives the published result exactly: 192 caught, 32 false alarms, 88 missed.
- **The share of the decision on insult words hardly moves.** It rises by 3.5 points in messages with a common insult (95% interval 0.6 to 6.6) and 5.2 points in the others (2.9 to 7.8). As a main measure this is weak.
- **Game words gain weight.** "feed", "feeder", "noob" and "learn" push the League filter towards toxic much more than the original.
- **Context is used for most words, but not for "noob".** Ten game words or phrases were put in one harmless and one insulting sentence each. The League filter flags 9 of the 10 insults and 2 of the 10 harmless sentences, both with "noob" ("sorry im a noob"). In training, 194 of the 202 messages with "noob" are toxic.
- **The champion's name can change the decision.** Swapping it among eight names changes 15 of 310 decisions in the League filter (p < 0.001, Cochran's Q) and 4 in the original (p = 0.11).
- **The labels are not clean.** Of the 87 repeated texts that are labelled toxic at least once, 39 are also labelled harmless ("shut up" is toxic 11 times out of 14). Some of this may be context. Several of the 32 false alarms read as real insults.

**Suggested change:** make the same-word pairs the main experiment. The author writes about 100 pairs from experience of the game, and a second player checks them. SHAP then explains the failures.

### Originality

- The L2DTnH paper adapts the filter once, with one data size, and a text search finds no explainability in it.
- [Lee et al. (2025)](https://toknowpress.net/ISBN/978-961-6914-20-8/117.pdf) detect toxic Dota 2 chat and name word contributions and LIME as future work.
- [CONDA (2021)](https://arxiv.org/abs/2106.06213) already labels Dota 2 messages as explicitly or implicitly toxic, so the types here must build on that split.
- [Röttger et al. (2022)](https://arxiv.org/abs/2210.11359) vary the amount of training data for hate speech across languages, not games.
- [Kennedy et al. (2020)](https://arxiv.org/abs/2005.02439) use explanations to find hate speech classifiers that rely on identity words, not games.
- No study combining these for game chat was found, in a limited search.

### Risks

- Only 280 toxic test messages, so intervals will be wide.
- Riot's own system is not public, so the results describe an open filter and not Riot's.
- An idea that adapting to gamers makes the filter forgive slurs was tested and not supported, though few messages contain them.
- **Course topics:** explainability, data-centric AI, imbalanced data (9% toxic)

### Future work: review the whole L2DTnH repository

Asked for by the author on 2026-12-22. Go through every folder and look for anything worth using. Leads seen so far, none of them studied yet:

- predictions of six other filters and of Llama 3.2 on the same messages
- the same chats grouped by match and by consecutive messages, which would show whether context helps
- for each message: champion, time, report reason, and whether the writer seems to be the reported player, an ally or an enemy. Among the 280 toxic test messages, only 92 are marked as the reported player's.
- how the decision threshold of 0.58 was chosen, and whether test messages were used for it
- messages repeated between the training and test parts
- the authors' browser extension, which runs the filter on web pages

## E. Same contact, different jersey: would an AI referee treat stars and rookies alike?

- **Question:** given the same description of a play, does a language model change its foul decision when only the player's name changes?
- **What changes:** the identity in the description (star, rookie, unknown name)
- **Measured:** how often the decision flips and in whose favour, and how often it matches the league's verdict. Unlike B, there is a correct answer to compare with.
- **Data:** the NBA's Last Two Minute reports, 4,479 games from 2015 to 2025 ([compiled dataset, MIT](https://github.com/atlhawksfanatic/L2M))
- **Already published:** [RefereeBench](https://arxiv.org/abs/2604.15736) tests AI models as referees from video. No study swapping identities was found in a quick search. A full originality check is still to be done.
- **Main risk:** many descriptions already give the answer away, so borderline plays have to be selected by hand.
- **Course topics:** bias and fairness, explainability through counterfactuals

## Dropped

- **B. Same stats, different passport.** Already done in football, under the same title: [an audit of four language models as scouts](https://github.com/requenams/sloan-llm-scout-audit), from September 2026, with 147 players and only the nationality or league changed. A basketball version would be the "changing datasets" twist that the assignment rules out. There is also no correct grade to compare with.
- **A. Nowhere to hide.** The method works, but basketball is only a convenient dataset for it and the objective is weak.
- **C. Small schools, thin data.** The author does not find it useful.
- **Ranking leagues or schools by difficulty.** It would rest on the few players who changed league, and the link to responsible AI is weak.
- **Does a referee's race affect calls?** The main result for the NBA was [published in 2024](https://repository.lsu.edu/economics_pubs/32), the reports do not say which referee made each call, and race would have to be assigned by looking at people.
- **Do models trained on All-NBA votes inherit voter bias?** Team wins are a fair reason to vote for someone, so it is hard to call the effect bias.
