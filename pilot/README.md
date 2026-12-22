# Pilot: what does League training teach a toxicity filter?

Exploratory. Needs the two models in `models/` and the L2DTnH files in `data/raw/l2dtnh/`; sources are in `docs/sources.md`.

```
uv run python pilot/explain.py base     # about 6 minutes each on a CPU
uv run python pilot/explain.py lol
uv run python pilot/analyse.py
uv run python pilot/extra_checks.py
uv run python pilot/same_word_test.py
uv run python pilot/robustness.py
uv run python pilot/idea_checks.py
uv run python pilot/threat_check.py
uv run python pilot/balanced_check.py
```

Summaries go to `results/pilot/*.json`. The CSV files contain players' chat messages, so they stay out of git.
