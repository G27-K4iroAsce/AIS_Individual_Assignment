---
name: topic-proposal
description: Find, compare and write up a topic for the AI and Society individual assignment, ending in a title and description ready for the instructor's approval sheet. Use whenever the user talks about choosing a theme, brainstorming project ideas, checking whether an idea is original or feasible, rewriting the proposal, or answering the instructor's comments on it, even if they never say "proposal".
---

# Topic proposal

The goal is a proposal the instructor can approve on first reading, for a study the user can finish by the deadline and wants to spend two weeks on.

Read `docs/assignment-brief.md` and `notes/instructor-feedback.md` first. The feedback file shows what gets approved, cut down or sent back in this course, which generic research advice cannot tell you.

## 1. Know the constraints

Work out the days left until the deadline, minus about four for writing. Ask the user about interests, domains they know, and methods they are comfortable with, unless they have already said. One short question is enough; a topic they care about produces better reflections, and those are worth 7 points.

Hardware: a desktop-class setup with an 8 GB RTX 2070. Tabular studies are comfortable, small vision or language models are possible, and training large models is not.

## 2. Generate, then discard

Draft 8 to 10 rough ideas and keep the 3 or 4 best. Write each as:

- **Question:** one sentence ending in a question mark
- **What changes:** the single factor being varied
- **What is measured:** one main outcome
- **Data:** named datasets that exist
- **Who is affected:** the people and the decision

An idea that cannot fill these five lines is not ready. Drop it or sharpen it.

Good places to look: an assumption practitioners make without testing, a rule or law that prescribes a procedure, a step in the pipeline treated as neutral, or two course topics whose interaction nobody measures.

## 3. Check each survivor

- **Taken?** Search `notes/works-2025-26.md` and `notes/works-2026-27.md` for the method and for the question, not just title words.
- **Published?** Give the surviving ideas to the `novelty-scout` agent. A close paper is not fatal, but the proposal must say what it adds.
- **Data real?** Open the dataset page. Confirm it downloads without special access and has the needed columns, enough rows in the smallest group, and a licence that allows use. Plans built on remembered datasets fail here most often.
- **Affordable?** Count the runs: datasets x levels x methods x models x seeds, times seconds per fit. If that exceeds a few hours, cut a factor.

## 4. Compare

Give the user a short table: question, closest existing work, main risk, and expected strength against the rubric. Then recommend one and say why. The user chooses.

## 5. Write the entry

The sheet needs a title and a brief description. Aim for 120 to 220 words that cover, in this order:

1. The problem and who it affects
2. The question
3. The data
4. What varies, and what is held fixed
5. How it is measured
6. The hypothesis, worded so it could turn out wrong
7. Which course topics it connects

Write in plain first person, the way the user would say it to the instructor. Use two or three paragraphs of prose without labels such as "Question:" or "Data:", because the other entries in the sheet are prose. The list above is for checking that nothing is missing. Leave out optional extras: the instructor tends to cut them, and they make the core harder to see.

Before showing it, run the `rubric-reviewer` agent in proposal mode and fix what it finds.

Save the shortlist to `docs/topic-shortlist.md` and the final text to `docs/proposal.md`. The user pastes it into the sheet themselves. When the instructor comments, record the comment and the decision in `docs/proposal.md`, because the experiment plan has to follow it.
