---
name: report-writing
description: Draft, tighten and check the 6-page report for the AI and Society assignment, including discussion, related work, references, figures and the final submission check. Use whenever the user works on any section of the report, asks how to interpret or discuss results, needs citations, is over the page limit, or is preparing to submit.
---

# Report writing

Read `docs/assignment-brief.md` for the rubric and format. The report is the user's individual work and they may have to defend it, so the argument and the interpretation need to come from them. Help them find it, structure it and say it clearly.

## Reflections come from the user

This criterion is worth 7 points and is the one a generic text fails. Before drafting the discussion, show the user the main figure and ask a few of these:

- What did you expect, and what surprised you?
- What else could explain this result?
- Who gains and who loses if someone acts on this finding?
- What would you tell a practitioner to do differently on Monday?
- What can this study not say, and why?

Build the discussion from their answers. If an answer goes further than the data allows, say so.

## Space

Six two-column pages go quickly, and references count towards them (the appendix does not). A starting split that follows the points:

| Section | Pages |
|---|---|
| Abstract and introduction | 0.9 |
| Related work | 0.7 |
| Method | 1.4 |
| Results and discussion | 2.3 |
| Conclusion | 0.3 |
| References | 0.4 |

Two or three strong figures are enough. Full tables, extra datasets and hyperparameters go in the appendix, and the main text must make sense without it.

## Every claim has a source

- Each number comes from a file in `results/`. Generate tables by script so they cannot drift from the data.
- Match the wording to the evidence. "Caused" needs the controlled comparison; otherwise use "was associated with".
- Results that contradict the hypothesis go in the main text.
- Confirm that each reference exists by opening its DOI, publisher or arXiv page, and check that it says what it is cited for. Never write a reference from memory: invented citations are easy to produce and serious in graded work.
- Prefer the published version over the preprint. Cite datasets, libraries and borrowed code too, starting from `docs/sources.md`.

For finding and screening papers, use the `ecc:scientific-thinking-literature-review` skill.

## Format

Use the template linked in the brief: two-column REVTeX 4-1, 10pt. Tectonic is installed on this machine: run `tectonic main.tex` inside `report/`. The source also compiles on Overleaf. The figures come from `pilot/chat/figures.py`, so change the program and not the picture.

Make figures at column width (about 3.4 inches) with text readable at that size, and check that they still work in greyscale.

Write plainly: short sentences, concrete subjects, no filler openings. State the finding first and the detail after it.

## Before submitting

1. Run the `rubric-reviewer` agent in report mode and deal with its findings.
2. Run the `experiment-auditor` agent to match the report's numbers to `results/`.
3. Follow the README from a fresh clone and confirm that it reproduces the figures.
4. Check the page count, the repository URL in the report, that the repository is public, and that `notes/` is not in it.
5. Add the "Acknowledgements" section the FAQ requires when LLMs were used (`docs/moodle-faq.md`, question 3). Describe what they were really used for, including topic ideas and code, from the record in `docs/sources.md`. The FAQ's sample sentence covers less than that, so do not copy it as is.

The user submits it themselves.
