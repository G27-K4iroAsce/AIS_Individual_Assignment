# Idea 2: explain a ban, as if we were Riot

**In short:** too thin alone, good as half a page inside idea 1. The moderator removed it as a separate project after round 1. A 2026 study already asked players about explained bans, and our data has no ban decisions.

## Downloaded

Nothing extra. It uses the two filters and the messages of [idea 1](1-game-talk-or-threat.md).

## One example

"kill yourself to tower so he gets no gold" is a normal League call. The general filter gives it 0.91 out of 1. Shapley values show how much each word pushed the score, and "kill" pushes the most. A player who sees "flagged because of: kill" could answer "that is how you deny gold". A player who sees only "you were toxic" could not.

## Report

Code: `pilot/chat/explain.py` (Shapley values), `pilot/chat/kill_yourself.py` (the examples). Numbers: `results/pilot/chat/kill_yourself.json`.

- The explanation runs on both filters, and the method was checked by an auditor agent.
- What it shows is why the *filter* reacted. It cannot show why a player was banned, because bans also use reports, history and rules that we do not have.
- [Holland et al. (CHI 2026)](https://findanexpert.unimelb.edu.au/scholarlywork/2291980-explainable%20moderation%20in%20multiplayer%20games%20-%20player%20responses%20to%20explanations%20of%20an%20automated%20temporary%20ban) already studied how players respond to an explained ban (abstract read only).
- Europe's Digital Services Act asks platforms to give reasons for moderation decisions (Article 17). It does not ask for highlighted words, and whether it covers in-game chat is not settled.

## Plan, inside idea 1

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | with idea 1, step 7 | **By hand:** pick three sentences from the final results: one correct flag, one wrong flag, one missed threat. | none | three cases |
| 2 | same day | Compute the word contributions for the three. | `controlled-experiment` | one small figure |
| 3 | same day | **By hand:** as the player, write the appeal you would send with and without the highlighted words. | none | two short appeals |
| 4 | in the report | Half a page: does the explanation let the player contest the flag? | `report-writing` | paragraph in your words |

**To make it a full project** you would need about 20 players judging explanations, with consent, before 30 December. That is not realistic over Christmas.
