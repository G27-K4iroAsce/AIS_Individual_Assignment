# Sources and tools used

Everything external that enters the project goes here when it is first used: datasets, libraries, borrowed code, papers and AI tools. The report's references and Acknowledgements are written from this list.

## AI tools

| Date | Tool | Used for |
|---|---|---|
| 2026-12-21 | Claude Code (Claude Opus 5.6) | Set up project instructions; suggested candidate topics; searched for related work, checked dataset availability, ran exploratory counts and pilots, and marked the ideas against the rubric |
| 2026-12-22 | Claude Code (Claude Opus 5.6) | Wrote and ran the pilot in `pilot/`, including all its sentence pairs except two examples by the author. Five agents reviewed the possible directions (instructor's view, methods audit, game moderation, and two originality searches) |
| 2026-12-22 | Claude Code (Claude Opus 5.6), overnight | A debate between seven agents (`docs/debates/`), originality searches, all pilots in `pilot/`, the practice sentences, champion sentences and voice phrases, the reports and plans in `docs/ideas/`, and an error check by separate agents |
| 2026-12-28 | Claude Code (Claude Opus 5.6) | Rewrote the calendar, wrote the first draft of the section on the training (`report/training.md`) and the code that keeps the trained filters and checks the author's pairs |
| 2026-12-28 | Claude Code (Claude Opus 5.6) | Drafted sentence pairs for the test, which the author accepted, edited or refused one by one. 2 of the 44 pairs start from the author's words, 17 from the author's idea and 25 from an AI draft (`docs/pairs-notes.md`). A separate agent read them to find unclear ones. It was not a blind test, because it had seen part of the author's notes |
| 2026-12-29 | Claude Code (Claude Opus 5.6) | Made the page where friends label the messages, the template of the report (`report/template.html`), the "you" and "him" versions of the pairs (`data/chat/other_versions.csv`), the [night plan](night-plan.md) and the programs for the tables and figures. Separate agents checked them. The discussion questions come from our conversations, and the answers are left empty for the author |
| 2026-12-29 | Claude Code (Claude Opus 5.6), alone from 4:20 | Ran the 30 trainings, the scoring and the analyses. Proposed the secondary analyses. Wrote the first draft of `report/main.tex` (related work, method, results, captions, limits and appendix), the README and `docs/night-report.md`. Separate agents checked the programs, the trainings, the numbers and the text. The introduction, the discussion and the conclusion are empty, for the author |
| 2026-12-29 | Claude Code (Claude Opus 5.6), evening | Opened the extra test after the prediction of the author, wrote it in the draft, scored four messages about the turret (two by the author), and polished an email to the instructor. A separate agent calculated the extra test again |
| 2026-12-29 | Claude Code (Claude Opus 5.6), 23:00 | Read the training script of the authors of L2DTnH again, wrote `pilot/chat/chair.py`, and wrote the comparison in the night report and in the appendix of the draft. Rewrote the email to the instructor |
| 2026-12-30 | Claude Code (Claude Opus 5.6), alone from 3:00 | Asked by the author: ran 30 more trainings (`recipe.py`, `longer.py`), wrote the programs that compare them and that count the false positives, and wrote the first draft of the whole report, now also the abstract, the introduction, the discussion and the conclusion. The draft uses notes and messages of the author (blue) and has opinions that the assistant suggested (purple), which the author has to accept, change or remove. Separate agents checked the numbers and the text |
| 2026-12-22 | Qwen3 8B and Phi-4 mini, run on this computer | Tested as referees and as chat moderators. They are the object of the pilots, not writing tools |

## Datasets

Downloaded on 2026-12-22. All are kept out of git, in `data/raw/`.

| Data | Folder | Size | Licence |
|---|---|---|---|
| L2DTnH League chat: training and test messages, published predictions ([repository](https://github.com/irdin-pekaric/esorics26_toxicity)) | `l2dtnh` | 2 MB | MIT |
| NBA Last Two Minute reports ([repository](https://github.com/atlhawksfanatic/L2M)) | `l2m` | 39 MB | MIT |
| League of Legends ranked matches ([page](https://huggingface.co/datasets/BoostedJonP/league_of_legends_match_data)) | `lol-matches` | 12 MB | Apache 2.0 |
| Speech Accent Archive, 12 recordings: 2 English, 4 Portuguese, 2 Arabic, 2 French, 2 Mandarin ([site](https://accent.gmu.edu/)) | `speech-accent` | 6 MB | CC BY-NC-SA 4.0 |

Made here, not downloaded: `voice-synth` (48 clips with the Windows voices Zira and Helia) and `voice-accent` (1,036 clips with the Piper voices).

Consulted while choosing a topic, without being downloaded: CONDA, League of Legends Tribunal chat logs, Sports Roster Data, football-data.co.uk, the Malaga treadmill database (PhysioNet), the Lövdal et al. runner data and notebook, and catalogue pages for FACET, the FOOTBALL corpus and college basketball statistics. Links are in `docs/topic-shortlist.md` and `docs/topic-options.md`.

Counted online on 2026-12-28, without being downloaded: the comments that trained Toxic-BERT, from the Jigsaw Toxic Comment Classification Challenge ([public copy](https://huggingface.co/datasets/thesofakillers/jigsaw-toxic-comment-classification-challenge), CC0, the comments CC BY-SA 3.0). To be cited in the section on the training.

Also read the README of [requenams/sloan-llm-scout-audit](https://github.com/requenams/sloan-llm-scout-audit) (football scouting audit), which is why idea B was dropped.

## Models

Kept out of git, in `models/`.

| Model | Folder | Size | Licence |
|---|---|---|---|
| [Toxic-BERT](https://huggingface.co/unitary/toxic-bert) | `toxic-bert` | 438 MB | Apache 2.0 |
| Toxic-BERT trained on League chat, from the L2DTnH repository | `toxic-bert-lol` | 438 MB | MIT |
| [Roblox voice safety classifier v2](https://huggingface.co/Roblox/voice-safety-classifier-v2) | `roblox-voice-v2` | 481 MB | CC BY-SA 3.0 |
| Piper voice `en_US-arctic-medium`, 18 speakers | `piper` | 77 MB | 7 speakers free for any use, 11 without a licence statement |
| Piper voice `en_US-l2arctic-medium`, 24 non-native speakers | `piper` | 77 MB | CC BY-NC 4.0 |
| [Whisper small.en](https://huggingface.co/Systran/faster-whisper-small.en), speech recogniser | `whisper` | 464 MB | MIT |
| [Qwen3 8B](https://huggingface.co/Qwen/Qwen3-8B-GGUF), 4 bit | `qwen3-8b` | 5.0 GB | Apache 2.0 |
| [Phi-4 mini](https://huggingface.co/unsloth/Phi-4-mini-instruct-GGUF), 4 bit | `phi4-mini` | 2.5 GB | MIT |

Made here: `own`, our own League filters, trained with a clean split.

The accent and sex of the arctic speakers come from the [Pyroomacoustics](https://github.com/LCAV/pyroomacoustics) source code. Those of the l2arctic speakers come from the corpus documentation.

## Libraries and code

- Matplotlib 3.11.2, for the figures (added on 29 December).
- PyTorch, Transformers, pandas, NumPy, SciPy, scikit-learn, soundfile, piper-tts and faster-whisper. Exact versions are in `uv.lock`.
- [llama.cpp](https://github.com/ggml-org/llama.cpp), release b13590, Windows Vulkan build (MIT), to run the two language models. In `models/llama.cpp`.
- The Shapley values are computed by our own code in `pilot/chat/explain.py` and `pilot/blame/who_lost.py`, without the `shap` library.
- `pilot/chat/retrain.py` and `pilot/chat/recipe.py` follow the training settings of the L2DTnH authors' script `finetune_english_only.py` (MIT).
- Related project, read but not used: [trevoen/machine-learning-interpretability](https://github.com/trevoen/machine-learning-interpretability), an explanation of the same League data before and after training. It trains DistilBERT, BERT, RoBERTa and Toxic-BERT, but the trained models are not in the repository and it has no licence, so its code cannot be reused. Must be cited, because the topic is idea 1.
- Other ready-made toxicity filters, not downloaded. The L2DTnH authors tested them on League chat and their predictions are in the same repository: [unbiased-toxic-roberta](https://huggingface.co/unitary/unbiased-toxic-roberta) (499 MB, Apache 2.0), [roberta_toxicity_classifier](https://huggingface.co/s-nlp/roberta_toxicity_classifier) (501 MB, OpenRAIL++), [bert-toxic-comment-classification](https://huggingface.co/JungleLee/bert-toxic-comment-classification) (438 MB, AFL 3.0), [toxic-comment-model](https://huggingface.co/martin-ha/toxic-comment-model) (268 MB, no licence stated), and ToxiGuardrail, by nicholasKluge (page not opened yet).
- Papers opened on 2026-12-22 for the chosen question, to be cited: [ToxBuster, Yang et al. (2023)](https://arxiv.org/abs/2310.18330), [Chen et al. (2022)](https://arxiv.org/abs/2204.08039), [Checking HateCheck, Luz de Araujo and Roth (2022)](https://arxiv.org/abs/2204.04042).
- Paper opened on 2026-12-28 for discussion question 6 (abstract only, read the paper before citing details): Pavlopoulos, J., Sorensen, J., Dixon, L., Thain, N., and Androutsopoulos, I. (2020). *Toxicity Detection: Does Context Really Matter?* ACL 2020, pages 4296 to 4305. [doi:10.18653/v1/2020.acl-main.396](https://aclanthology.org/2020.acl-main.396/)

## References of the report

Opened on 29 December 2026 by separate agents, which compared each page with the sentence we want to write. "What we can say" is as far as the page supports it.

| | Reference | What we can say | What was read |
|---|---|---|---|
| 1 | Röttger, P., Vidgen, B., Nguyen, D., Waseem, Z., Margetts, H., and Pierrehumbert, J. (2021). *HateCheck: Functional Tests for Hate Speech Detection Models*. ACL-IJCNLP 2021, 41 to 58. [doi:10.18653/v1/2021.acl-long.4](https://aclanthology.org/2021.acl-long.4/) | 29 functional tests with short messages written for each one. 11 of them are harmless messages that contrast with hateful ones. Messages where the people disagreed were left out (173 of 3,901), as we do | abstract and most of the text |
| 2 | Gardner, M., and 25 others (2020). *Evaluating Models' Local Decision Boundaries via Contrast Sets*. Findings of EMNLP 2020, 1307 to 1323. [doi:10.18653/v1/2020.findings-emnlp.117](https://aclanthology.org/2020.findings-emnlp.117/) | small changes by hand to test examples, which typically change the right label. Models did much worse on them in 10 datasets | abstract |
| 3 | Luz de Araujo, P. H., and Roth, B. (2022). *Checking HateCheck: a cross-functional analysis of behaviour-aware learning for hate speech detection*. NLP Power! workshop, 75 to 83. [doi:10.18653/v1/2022.nlppower-1.8](https://arxiv.org/abs/2204.04042) | training on HateCheck helped on held-out groups of the same kind, and made the filter worse on held-out classes of tests and on normal hate speech data | abstract on arXiv |
| 4 | Guragain, A., Estecha-Garitagoitia, M., D'Haro Enríquez, L. F., and de Córdoba, R. (2026). *thaulab@EEUCA 2026: Who Said What to Whom? A Targeting-Aware Neural-Symbolic Pipeline for Gaming Toxicity Detection*. Preprint, [arXiv:2607.20447](https://arxiv.org/abs/2607.20447) | they name the contrast "kill that Tiger" and "kill yourself", and report no test on such pairs. They do report that finding the target helps in total | most of the text |
| 5 | Yang, Z., Grenon-Godbout, N., and Rabbany, R. (2023). *Towards Detecting Contextual Real-Time Toxicity for In-Game Chat* (ToxBuster). Findings of EMNLP 2023, 9894 to 9906. [doi:10.18653/v1/2023.findings-emnlp.663](https://aclanthology.org/2023.findings-emnlp.663/) | a filter for game chat that also uses the chat history and metadata, in three games. It shows toxicity in general by number of messages, not threats | abstract, and one table on 22 December |
| 6 | Chen, H., Zheng, G., Awadallah, A. H., and Ji, Y. (2022). *Pathologies of Pre-trained Language Models in Few-shot Fine-tuning*. Insights from Negative Results in NLP, 144 to 153. [doi:10.18653/v1/2022.insights-1.20](https://aclanthology.org/2022.insights-1.20/) | they explain the predictions with sampling Shapley and compare the explanations at several amounts of data, from 0 to 1%. With few examples, the model gains with words that are not about the task | most of the text |
| 7 | Pavlopoulos, J., Sorensen, J., Dixon, L., Thain, N., and Androutsopoulos, I. (2020). *Toxicity Detection: Does Context Really Matter?* ACL 2020, 4296 to 4305. [doi:10.18653/v1/2020.acl-main.396](https://aclanthology.org/2020.acl-main.396/) | on Wikipedia, the conversation can change what people call toxic (5% of the posts in one experiment), and they found no evidence that it makes the classifiers better | abstract |
| 8 | Lundberg, S. M., and Lee, S.-I. (2017). *A Unified Approach to Interpreting Model Predictions*. NIPS 2017, volume 30. [Page](https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html) | Shapley values give each input feature its part of one prediction. "Feature" is general: that ours are words is our choice | abstract |
| 9 | Dixon, L., Li, J., Sorensen, J., Thain, N., and Vasserman, L. (2018). *Measuring and Mitigating Unintended Bias in Text Classification*. AIES 2018, 67 to 73. [doi:10.1145/3278721.3278729](https://research.google/pubs/measuring-and-mitigating-unintended-bias-in-text-classification/) | an imbalance in the training data can give a toxicity filter an unintended bias about some words. They balance the training data to reduce it | abstract |
| 10 | Fleiss, J. L. (1971). *Measuring nominal scale agreement among many raters*. Psychological Bulletin 76, 378 to 382. doi:10.1037/h0031619 | the measure of agreement | the data on Semantic Scholar, and again on Crossref on 29 December |
| 11 | Cohen, J. (1960). *A Coefficient of Agreement for Nominal Scales*. Educational and Psychological Measurement 20(1), 37 to 46. doi:10.1177/001316446002000104 | the measure of agreement for two people | the data only, on Crossref |
| 12 | D'Amour, A., et al. (2022). *Underspecification Presents Challenges for Credibility in Modern Machine Learning*. Journal of Machine Learning Research 23(226), 1 to 61. [Page](https://jmlr.org/papers/v23/20-1335.html) | models with the same quality in the usual test can behave very differently in use. One of their examples is language | abstract and introduction, 30 December |
| 13 | Geirhos, R., et al. (2020). *Shortcut learning in deep neural networks*. Nature Machine Intelligence 2, 665 to 673. [doi:10.1038/s42256-020-00257-z](https://arxiv.org/abs/2004.07780) | a shortcut is a rule that works in the usual test and fails in harder conditions | abstract on arXiv, and the data on Crossref, 30 December |
| 14 | ADL (2024). *Hate Is No Game: Hate and Harassment in Online Games 2023*. [Page](https://www.adl.org/resources/report/hate-no-game-hate-and-harassment-online-games-2023) | 76% of the adult players in the United States said that they were harassed in online multiplayer games in 2023. No number about threats | the page, 30 December |
| 15 | Riot Games. *Community Pact*. [Page](https://www.riotgames.com/en-us/community-pact) | threatening someone or wishing them harm is not allowed, and the punishment can be a permanent suspension | the page, 30 December |
| 16 | European Union (2022). *Regulation 2022/2065 (Digital Services Act)*, Article 17. [Copy of the article](https://www.eu-digital-services-act.com/Digital_Services_Act_Article_17.html) | a platform has to give the reasons for a restriction, and say if it used automated means | the text of the article on a copy, not in the Official Journal, 30 December |
| 17 | Jo, T., and Japkowicz, N. (2004). *Class imbalances versus small disjuncts*. ACM SIGKDD Explorations Newsletter 6(1), 40 to 49. doi:10.1145/1007730.1007737 | a small group inside a class (a small disjunct), and not the ratio of the classes, can be what makes a classifier lose performance | abstract on OpenAlex, 30 December |
| 18 | Marx, C., Calmon, F., and Ustun, B. (2020). *Predictive Multiplicity in Classification*. ICML 2020, PMLR 119, 6765 to 6774. [Page](https://proceedings.mlr.press/v119/marx20a.html) | models that are almost equally good can give different predictions for the same case | abstract, 30 December |
| 19 | Paszke, A., et al. (2019). *PyTorch*. NeurIPS 32. Wolf, T., et al. (2020). *Transformers*. EMNLP demos, 38 to 45. [Page](https://aclanthology.org/2020.emnlp-demos.6/). Pedregosa, F., et al. (2011). *Scikit-learn*. JMLR 12, 2825 to 2830 | the libraries of the programs, in one reference | the data, 30 December |

The data, the model, BERT and the published filter are in [report/training.md](../report/training.md).

To compile the report here, [Tectonic 0.17.0](https://github.com/tectonic-typesetting/tectonic/releases) is installed on this computer since 30 December (official release, checksum checked). It is a tool for the text, and the experiments do not need it.
