# AI and Society: individual assignment

Master's in Artificial Intelligence, University of Porto, 2026/27. An individual experimental study on a responsible-AI topic: a report of up to 6 pages plus reproducible code. **Due 5 January 2027.**

**Status:** topic chosen by the author on 2026-12-22: idea 1, how the amount of League chat changes what a toxicity filter does with "kill". The text is in `docs/proposal.md`, not yet sent. The instructor must approve it in the shared sheet. All ideas are in `docs/ideas/all-ideas.md`. Update this line as the project moves.

## Where things are

- `docs/assignment-brief.md`: rules, rubric, deliverables, links. Read it before planning or reviewing.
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
