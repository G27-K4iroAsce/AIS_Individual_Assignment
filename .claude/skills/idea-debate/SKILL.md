---
name: idea-debate
description: Run a moderated debate between agents about project ideas for the AI and Society assignment, with supporters, critics and a moderator, and show the user the conversation. Use when the user asks for a debate, an ensemble or several opinions, wants pros and cons of ideas, or is stuck between options.
---

# Idea debate

The point is to find out which ideas survive criticism, and to let the user read how. The user makes the final choice.

## 1. Write the brief

One page in the scratchpad: each idea with an example, who proposed it, the latest evidence and the known problems. Speakers argue from this page, so check its numbers against `results/` first, and include results that hurt the favourite.

## 2. Choose the speakers

- **Supporters** (`idea-supporter`): one per group of related ideas. Every idea has someone defending it.
- **Critics** (`idea-critic`): three points of view: the instructor, the methods, and the deadline and the student.
- **Moderator** (`debate-moderator`): one.

If these agent types are not loaded in the session, use `general-purpose` agents and tell them to follow the role file in `.claude/agents/`.

## 3. Run the rounds

1. **Openings:** all supporters and critics at the same time, up to 250 words each. They have not seen each other.
2. **Questions:** the moderator reads the openings, cuts ideas, and asks each speaker one question.
3. **Answers:** each speaker reads the openings and answers, up to 150 words, then votes for a first, second and third idea. Continue the same agents, so they remember what they said.
4. **Verdict:** the moderator decides, idea by idea.

Check any new fact that decides the result before repeating it to the user.

## 4. Show it

Save the conversation in `docs/debates/<date>-<subject>.md`, with the speakers' own words. Give the user the verdict, the exchanges that changed something, and a link to the file. Agents are not experts and their votes are not evidence, so say what still has to be tested.
