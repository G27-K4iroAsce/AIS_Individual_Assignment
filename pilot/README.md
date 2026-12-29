# Pilots

Exploratory tests, used to choose a topic. None of this is the final study: the word lists are rough, and the sentences were written by the AI assistant, except two examples by the author. The reports are in `docs/ideas/`. The data and models are listed in `docs/sources.md` and are not in git.

Run everything from the repository root. Results go to the folder with the same name in `results/pilot/`.

## chat: ideas 1, 2 and 3

```
uv run python pilot/chat/explain.py base       # about 6 minutes each on a CPU
uv run python pilot/chat/explain.py lol
uv run python pilot/chat/analyse.py            # needs both files above
uv run python pilot/chat/extra_checks.py
uv run python pilot/chat/same_word_test.py
uv run python pilot/chat/robustness.py
uv run python pilot/chat/idea_checks.py
uv run python pilot/chat/threat_check.py
uv run python pilot/chat/balanced_check.py
uv run python pilot/chat/kill_yourself.py
uv run python pilot/chat/retrain.py current 0  # about 15 to 25 minutes each: labels (current, old), seed (0, 1, 2)
uv run python pilot/chat/practice_pairs.py     # needs the trained filters
uv run python pilot/chat/word_change.py explain base         # about 4 minutes; also own/current_0, own/current_1, own/current_2
uv run python pilot/chat/word_change.py report
uv run python pilot/chat/quieter_or_wiser.py explain base    # about 1 minute; same four filters
uv run python pilot/chat/quieter_or_wiser.py report
uv run python pilot/chat/example_pairs.py      # the ten examples in docs/writing-pairs.md
uv run python pilot/chat/you_or_him.py         # the author's question about "him"; needs the trained filters
uv run python pilot/chat/amount.py 500 0       # rehearsal of the chosen question: messages, seed. Uses about 3.4 GB of memory, so one at a time. Skips what is done
uv run python pilot/chat/amount_queue.py practice 0   # the same for all six sizes, one at a time; waits for memory and for the end of a match
uv run python pilot/chat/amount.py report
uv run python pilot/chat/amount_queue.py keep 0,1,2,3,4   # the 30 trainings of the study, before the sentences exist. Keeps the filters (6.5 GB)
uv run python pilot/chat/amount.py repeat             # are the first six trainings the same as in the rehearsal?
uv run python pilot/chat/amount.py score study        # measures the author's sentences with the kept filters. Scores in minutes, weights of the words in almost two hours
uv run python pilot/chat/amount.py report study kept
uv run python pilot/chat/published.py league           # the filter published by the authors of the data, only as a comparison. Then with "study", after the scoring
uv run python pilot/chat/my_pairs.py check     # the author's pairs: check, then "page" for the author and the friends who label them, then "compare" and "final"
uv run python pilot/chat/extra_messages.py study       # after the scoring: the messages without a clue and the later threats, only examples
uv run python pilot/chat/study_output.py               # after the report: the answer, the tables and the figures
uv run python pilot/chat/verbs.py              # which verbs the original filter reacts to
uv run python pilot/chat/training_facts.py     # the numbers in report/training.md
uv run python pilot/chat/no_clue.py            # how players labelled "kill you" without a clue, for discussion question 6
uv run python pilot/chat/amount.py check study        # before the real experiment: looks for mistakes in data/chat/pairs_final.csv
uv run python pilot/chat/violent_words.py      # how often "kill" and similar words are toxic in the training messages
```

The CSV files hold players' messages, so they stay out of git. The ones in `results/pilot/chat/amount/` hold only scores, so they are kept.

## voice: idea 4

```
powershell -File pilot/voice/make_speech.ps1
uv run python pilot/voice/score_speech.py
uv run python pilot/voice/accent_test.py speak
uv run python pilot/voice/accent_test.py score
uv run python pilot/voice/accent_test.py hear   # the slow part, about half an hour
uv run python pilot/voice/accent_test.py report
```

## referees: ideas 5 and 6

```
uv run python pilot/referees/label_sources.py
uv run python pilot/referees/find_mistakes.py      # can a label-cleaning tool find the referees' mistakes?
```

`choose_plays.py` writes the list of plays for the author to read by hand (`data/plays/to_read.csv`). It does not replace a list that exists. The verdicts are in `key.csv`, to be opened only at the end. `missed.csv` is the shorter list for idea 5.

`jersey_names.py` (the main test), `jersey_swap.py` (four names per group, only descriptive) and `chat/llm_check.py` ask a language model. Start it first, in another terminal, with one of the two commands at the top of `pilot/llm.py`. Then:

```
uv run python pilot/referees/jersey_names.py 60   # 10 to 25 minutes per model
uv run python pilot/referees/jersey_errors.py     # wrong calls caused by the name, from the saved answers (no server needed)
uv run python pilot/referees/jersey_swap.py 100
uv run python pilot/chat/llm_check.py
```

## blame: idea 8

```
uv run python pilot/blame/who_lost.py
```
