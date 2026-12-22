# Sources and tools used

Everything external that enters the project goes here when it is first used: datasets, libraries, borrowed code, papers and AI tools. The report's references and Acknowledgements are written from this list.

## AI tools

| Date | Tool | Used for |
|---|---|---|
| 2026-12-21 | Claude Code (Claude Opus 5.6) | Set up project instructions; suggested candidate topics; searched for related work, checked dataset availability, ran exploratory counts and pilots, and marked the ideas against the rubric |
| 2026-12-22 | Claude Code (Claude Opus 5.6) | Wrote and ran the pilot in `pilot/`, including all its sentence pairs except two examples by the author. Five agents reviewed the possible directions (instructor's view, methods audit, game moderation, and two originality searches) |

## Datasets

Used in the pilot, downloaded on 2026-12-22 and kept out of git:

- L2DTnH training and test messages, with the published predictions ([repository, MIT](https://github.com/irdin-pekaric/esorics26_toxicity))

Consulted while choosing a topic, with links in `docs/topic-shortlist.md`: L2DTnH and its published model predictions, CONDA, League of Legends Tribunal chat logs, NBA Last Two Minute reports, Sports Roster Data. Round 4 added: football-data.co.uk results, the Malaga treadmill database (PhysioNet), the Lövdal et al. runner data and notebook, `BoostedJonP/league_of_legends_match_data`, model cards of the Roblox voice safety classifiers, and catalogue pages for the Speech Accent Archive, FACET, the FOOTBALL corpus and college basketball statistics. Links are in `docs/topic-options.md`. On 2026-12-22 every file was requested to check access, without saving any of them.

Also read the README of [requenams/sloan-llm-scout-audit](https://github.com/requenams/sloan-llm-scout-audit) (football scouting audit), which is why idea B was dropped.

## Libraries and code

- Models: [Toxic-BERT](https://huggingface.co/unitary/toxic-bert) (Apache 2.0) and the League-trained version from the L2DTnH repository (MIT)
- Libraries: PyTorch, Transformers, pandas, NumPy, SciPy, scikit-learn. Exact versions are in `uv.lock`.
- The Shapley values are computed by our own code in `pilot/explain.py`, without the `shap` library
