# AI and Society: individual assignment

Master's in Artificial Intelligence, University of Porto, 2026/27. An individual experimental study on a responsible-AI topic: a report of up to 6 pages plus reproducible code. **Due 5 January 2027.**

**Status (2026-12-30):** topic chosen by the author: idea 1, how the amount of League chat changes what a toxicity filter does with "kill". The instructor accepted it (answer received on 29 December, her suggestions are in `docs/proposal.md`). The study is done: 31 pairs, 30 trainings, answer 2 (no useful sweet spot). Read `docs/draft-review.md` first (grade of the draft, flaws, what only the author can do), then `docs/night-report-30-dec.md` and `docs/experiment-plan.md` for the calendar and the rules. The extra test was opened on 29 December, after the author's prediction: with some of the pairs in the training the AUC goes from 0.542 to 0.757, but almost the same with "meet". On 30 December the author asked for 30 more trainings (like the authors of the data, and ours for longer): better at League chat (0.962 and 0.959 against 0.937), not better at threats, same answer. The author also asked for a first draft of the whole `report/main.tex`, and in the evening for a grade, corrections and figures (done): blue is what the author said, purple is an opinion that the assistant suggested, orange is missing (only the address of the code). The author answers the four questions of the review and rewrites it. Next: clean the repository and a notebook so that the professor can train the filters (1 January). All ideas are in `docs/ideas/all-ideas.md`. Update this line as the project moves.

## Where things are

- `docs/assignment-brief.md`: rules, rubric, deliverables, links. Read it before planning or reviewing.
- `docs/experiment-plan.md`: what to do each day, what is measured, and the rules fixed before the results.
- `docs/night-plan.md`: the steps after the training, with the skill and the agent of each one.
- `docs/training-steps.md`: the model, the data and every step of the training. The program writes one row per training in `results/study/training/record.md`.
- `report/`: drafts of the report. `template.html` shows the 6 pages, what goes in each part and the discussion points. `training.md` explains how the filter is trained.
- `docs/moodle-faq.md`: the course FAQ. References count towards the 6 pages, and LLM use must be declared in an Acknowledgements section.
- `notes/`: past and current proposals, and the instructor's feedback patterns. Git-ignored because it holds other students' work. Never commit or publish it.

## Workflow

| Stage | Skill | Agents it uses |
|---|---|---|
| Compare ideas | `idea-debate` | `idea-supporter`, `idea-critic`, `debate-moderator` |
| Choose and propose a topic | `topic-proposal` | `novelty-scout`, `rubric-reviewer` |
| Check a pilot or a plan | none | `pilot-tester`, `plan-checker` |
| Design and run experiments | `controlled-experiment` | `experiment-auditor` |
| Write and submit the report | `report-writing` | `rubric-reviewer`, `experiment-auditor` |

## Working rules

- The user is the author and has to be able to defend every choice. Explain methods as they come up, and get the interpretation of results from the user.
- Every reported number comes from a file in `results/`. Never fill in a plausible value.
- Every reference is confirmed by opening its page before it is cited.
- Record each dataset, library, borrowed piece of code and AI tool in `docs/sources.md` when it is first used. The assignment requires citing all of them.
- Keep the scope small: one factor varied, a few datasets, something 6 pages can explain properly.
- Use the project's uv environment, not the global Python.
