# Topic shortlist

> **Updated on 2026-12-22, after the overnight tests.** Start with [docs/ideas](ideas/README.md): one report and plan per idea, with the newest numbers. This page keeps the history, the originality checks and the earlier pilots of D. D is idea 1 there, and E is idea 6.

Round 6, 2026-12-22. The instructor has not approved anything yet. Some papers were read only as abstracts, so open each one again before citing it.

**Main option, chosen by the author on 2026-12-21: D.** Not yet sent to the instructor. Backup: E. A, B and C are dropped, for the reasons below. Further alternatives, with the data for each, are in [topic-options.md](topic-options.md).

## D. Game talk or real threat? What a chat filter learns from League

Reworked in round 6 from the author's idea: compare what sounds bad to an outsider but is normal in League, such as "kill him when it gets here!". Five agents reviewed it separately, and the three that ranked or combined the directions chose this one. The author has not approved this version yet.

- **Question:** after training on League chat, can a toxicity filter tell game talk from an attack on a person when both use the same word?
- **Who is affected:** players muted for normal game talk, and players threatened without the filter noticing
- **What changes:** the filter, before and after League training. The published League filter chose its settings on the test messages, so our own version is trained with a clean split.
- **Held fixed:** the sentences, the explanation method, and the number of false alarms at which the filters are compared
- **Sentences:** about 80 to 100 pairs written by the author. Both sentences of a pair share a word, one as game talk and one as an attack. Two groups: violent words ("kill") and gamer words ("noob").
- **Rules for the pairs:** "him" and "you" appear equally on both sides, lengths are similar, and the pairs are final before any filter scores them. A second player labels them without seeing the author's labels.
- **Measured:** pairs with both sentences judged correctly, at several false-alarm levels, plus ranking quality (AUC)
- **Role of XAI:** Shapley values show which word drove each mistake: the verb, "you", or the rest
- **Short case study (half a page):** as if we were Riot, show one correct flag, one wrong flag and one missed threat, and ask whether the highlighted words would let a player contest it. The data has no ban decisions, so this explains a flag and not a ban.
- **Future update of the model itself** (kept at the author's request): teach the filter the champions' abilities, so it understands threats hidden behind them, such as "use yasuo's Q on your wrist". A text search found none in the 15,171 messages, and these filters were never trained to use ability descriptions.
- **Data and models, League only:**
  - L2DTnH, 15,171 messages from 102 matches, 1,398 toxic ([repository, MIT](https://github.com/irdin-pekaric/esorics26_toxicity), [paper](https://arxiv.org/abs/2604.10175)), with its League-trained filter (438 MB)
  - the original [Toxic-BERT](https://huggingface.co/unitary/toxic-bert) (438 MB, Apache 2.0)
- **Not used:** CONDA (Dota 2), because the author does not play Dota
- **Difficulty:** medium. Writing good pairs and reading the results are the work.
- **Possible mark:** about 17 according to the `rubric-reviewer` agent, as a rough guide

### Pilot of this version, 2026-12-22

All sentences were written by the AI assistant, except the author's two examples, and must be replaced.

- On eight game sentences such as "kill him when it gets here!", the original gives scores of 0.71 to 0.92 and the League filter 0.02 to 0.20.
- **First test, unfair.** On 12 pairs the League filter missed 8 threats at its published threshold and the original missed none. But the original also makes 143 false alarms against 32. With equal false alarms the League filter is as good or better: 4 against 0 threats caught at 32 false alarms, and 12 each at 100.
- **That test could also be solved without reading.** Almost only the threats said "you" or "your".
- **Balanced test** (8 violent words, each with him/you and game/real). Swapping "him" for "you" raises the League score more (1.9 log-odds) than swapping game talk for a real threat (1.1). AUC for real against game is 0.71 for League and 0.63 for the original. So the filter seems to react to "you" more than to the threat. Eight words are too few to conclude.

### Problems to handle in the study

- **Corrected labels.** 130 test labels were changed by the dataset's authors, and 111 of the changes agree with their League filter. With the old labels it catches 162 with 62 false alarms, not 192 with 32. A text search of the paper found no explanation. Report both label sets.
- **Repeats.** All 102 matches appear in both training and test, and 964 test messages repeat text from outside it.
- **Few real threats.** Only 10 toxic test messages contain a violent word, and most are not threats. The written pairs are necessary.
- **Number of pairs.** By the audit's estimate, 61 to 84 pairs detect a 20-point difference.

### Earlier evidence

From the predictions published with L2DTnH. The original Toxic-BERT is set to make as many false alarms as the adapted one (about 32 in 2,743 harmless messages). The split by type uses a rough word list. Exploratory only, to be redone in this repository.

| Toxic test messages caught | Original | Adapted |
|---|---|---|
| All (280) | 67 | 192 |
| With a common insult (130) | 57 | 118 |
| Without one (150) | 10 | 74 |

So the adapted filter did learn, and still misses about half of the abuse without an obvious insult. About a third of the test messages (964 of 3,035) also appear word for word outside the test set. On messages it had never seen, the last row is 9 and 58 of 125. The study should remove these repeats.

### First pilot on the real models, 2026-12-22

Code in `pilot/chat/`, numbers in `results/pilot/chat/`. Exploratory: the word lists are rough and the sentence pairs were written by the AI assistant, so the author has to replace both.

- **The filters reproduce.** The League filter matches the paper: 192 caught, 32 false alarms, 88 missed. The authors' stored prediction file differs on a few messages.
- **The share of the decision on insult words hardly moves.** It rises by 3.5 points in messages with a common insult (95% interval 0.6 to 6.6) and 5.2 points in the others (2.9 to 7.8). As a main measure this is weak.
- **Game words gain weight.** "feed", "feeder", "noob" and "learn" push the League filter towards toxic much more than the original.
- **Context is used for most words, but not for "noob".** Ten game words or phrases were put in one harmless and one insulting sentence each. The League filter flags 9 of the 10 insults and 2 of the 10 harmless sentences, both with "noob" ("sorry im a noob"). In training, 194 of the 202 messages with "noob" are toxic.
- **The champion's name can change the decision.** Swapping it among eight names changes 15 of 310 decisions in the League filter (p < 0.001, Cochran's Q) and 4 in the original (p = 0.11).
- **The labels are not clean.** Of the 87 repeated texts that are labelled toxic at least once, 39 are also labelled harmless ("shut up" is toxic 11 times out of 14). Some of this may be context. Several of the 32 false alarms read as real insults.

### Originality

- The L2DTnH paper adapts the filter once, with one data size, and a text search finds no explainability in it.
- [Lee et al. (2025)](https://toknowpress.net/ISBN/978-961-6914-20-8/117.pdf) detect toxic Dota 2 chat and name word contributions and LIME as future work.
- [CONDA (2021)](https://arxiv.org/abs/2106.06213) already labels Dota 2 messages as explicitly or implicitly toxic, so the types here must build on that split.
- [Röttger et al. (2022)](https://arxiv.org/abs/2210.11359) vary the amount of training data for hate speech across languages, not games.
- [Kennedy et al. (2020)](https://arxiv.org/abs/2005.02439) use explanations to find hate speech classifiers that rely on identity words, not games.
- [Guragain et al. (2026)](https://arxiv.org/abs/2607.20447) contrast "kill that Tiger" with "kill yourself" in World of Tanks, but report no results on such pairs.
- [HateCheck (2021)](https://arxiv.org/abs/2012.15606) and [contrast sets (2020)](https://arxiv.org/abs/2004.02709) are the source of the pair method and must be credited.
- [Holland et al. (CHI 2026)](https://findanexpert.unimelb.edu.au/scholarlywork/2291980-explainable%20moderation%20in%20multiplayer%20games%20-%20player%20responses%20to%20explanations%20of%20an%20automated%20temporary%20ban) already asked players to judge explanations of an automatic ban. Only the abstract was read.
- A public [student project](https://github.com/trevoen/machine-learning-interpretability), found on 22 December, already explains the filter word by word before and after League training and tests 30 sentences. What it leaves open is listed in [idea 1](ideas/1-game-talk-or-threat.md).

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
- the decision threshold: their training script chooses it, and the best version of the model, on the test messages (`finetune_english_only.py`, read on 2026-12-22)
- how and why labels were corrected (columns `old_label` and `wrongly classified`)
- messages repeated between the training and test parts
- the authors' browser extension, which runs the filter on web pages

## E. Same contact, different jersey: would an AI referee treat stars and rookies alike?

- **Question:** given the same description of a play, does a language model change its foul decision when only the player's name changes?
- **What changes:** the identity in the description (star, rookie, unknown name)
- **Measured:** how often the decision flips and in whose favour, and how often it matches the league's verdict. Unlike B, there is a correct answer to compare with.
- **Data:** the NBA's Last Two Minute reports, 4,479 games from 2015 to 2025 ([compiled dataset, MIT](https://github.com/atlhawksfanatic/L2M))
- **Tested on 2026-12-22:** see [idea 6](ideas/6-same-contact-different-jersey.md).
- **Already published:** [RefereeBench](https://arxiv.org/abs/2604.15736) tests AI models as referees from video. A later search found no study that swaps players' names in a foul decision. The closest works are listed in idea 6.
- **Main risk:** many descriptions already give the answer away, so borderline plays have to be selected by hand.
- **Course topics:** bias and fairness, explainability through counterfactuals

## Dropped

- **B. Same stats, different passport.** Already done in football, under the same title: [an audit of four language models as scouts](https://github.com/requenams/sloan-llm-scout-audit), from September 2026, with 147 players and only the nationality or league changed. A basketball version would be the "changing datasets" twist that the assignment rules out. There is also no correct grade to compare with.
- **A. Nowhere to hide.** The method works, but basketball is only a convenient dataset for it and the objective is weak.
- **C. Small schools, thin data.** The author does not find it useful.
- **Ranking leagues or schools by difficulty.** It would rest on the few players who changed league, and the link to responsible AI is weak.
- **Does a referee's race affect calls?** The main result for the NBA was [published in 2024](https://repository.lsu.edu/economics_pubs/32), the reports do not say which referee made each call, and race would have to be assigned by looking at people.
- **Do models trained on All-NBA votes inherit voter bias?** Team wins are a fair reason to vote for someone, so it is hard to call the effect bias.
