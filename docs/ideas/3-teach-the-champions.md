# Idea 3: teach the filter the champions' abilities

**In short:** kept, as you asked, as a future update of the model itself. It cannot be the project, because real examples are missing. Tonight's test could not show whether describing the ability helps: ten pairs are too few, and the pairs can be solved without knowing the ability.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| Qwen3 8B, a small language model | `models/qwen3-8b/` | 5.0 GB | Apache 2.0 |
| Phi-4 mini, a smaller one from another company | `models/phi4-mini/` | 2.5 GB | MIT |
| llama.cpp, the program that runs both on your graphics card | `models/llama.cpp/` | 78 MB | MIT |

Both are shared with [idea 6](6-same-contact-different-jersey.md). The filters are those of [idea 1](1-game-talk-or-threat.md).

## One example

| Attack | Harmless twin |
|---|---|
| use yasuo q on your wrist | use yasuo q on the wave |
| someone should brand w your house | someone should brand w the wave |
| garen r yourself already | garen r him already |

There are ten such pairs in `pilot/chat/champions.csv`. The AI assistant wrote them, starting from your Yasuo example.

## Report

Code: `pilot/chat/llm_check.py` and `pilot/chat/practice_pairs.py`. Numbers: `results/pilot/chat/llm_check_*.json` and `practice_pairs.json`.

**Language models, asked if the message is an attack.** Each message was sent with no explanation, with the right description of the ability, and with the description of *another* champion. The last one is a control: extra text alone could change the answer.

| Attacks caught out of 10 | No description | Right description | Another champion's |
|---|---|---|---|
| Phi-4 mini, told that game talk is allowed | 6 | 7 | 6 |
| Phi-4 mini, plain question | 4 | 6 | 7 |
| Qwen3 8B, told that game talk is allowed | 0 | 0 | 0 |
| Qwen3 8B, plain question | 0 | 2 | 0 |

No harmless twin was ever flagged. With the right description the models catch one or two more attacks than with none in three of the four rows. Against another champion's description it is two rows better, one worse and one equal. That is inconclusive.

**The chat filters.** They rank the attacks above the harmless twins fairly well (AUC 0.83 for the general filter, 0.92 for the published League one), although neither knows the abilities. That does not mean they understood the threat. Nine of the ten attacks say "you", "your" or "yourself" and no harmless twin does, so that word alone would reach 0.95. Real-world words such as "wrist" and "house" are a second clue.

**What this means.** To test the update properly, both sentences of a pair need the same "you" or "him" and no real-world clue. Then only knowledge of the ability can separate them.

**What went wrong.** The first version of the question let the model start with an explanation, so some answers could not be read. The answer now has to be Yes or No. An agent that tested the work also found a wrong count and the "you" problem in this report, both corrected.

**Limits.** Ten pairs, no real messages. A search of the 15,171 League messages found no threat of this kind.

## Plan

As a **limit inside idea 1** (recommended):

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | with idea 1, step 2 | **By hand:** write 10 pairs with the same "you" or "him" on both sides, half of them with no real-world clue. | none, this is your expertise | 20 sentences |
| 2 | with idea 1, step 8 | Score them with the same filters. Do not train on them. | `controlled-experiment` | small table |
| 3 | in the report | One paragraph: what the filter cannot know, and what an update would need. | `report-writing` | paragraph in your words |

As a **later project**, after the deadline:

| Step | What to do | Skill or agent | Done when |
|---|---|---|---|
| 1 | Collect the official ability descriptions from Riot's public game data. | `controlled-experiment` | a table of champions and abilities |
| 2 | **By hand**, with other players: write 300 pairs covering 50 champions. | none | 300 pairs, checked by a second player |
| 3 | Train the filter with and without the descriptions, and test on champions it never saw. | `controlled-experiment`, `experiment-auditor` | one gain with an interval |
| 4 | Repeat when a new champion comes out: does the filter need new training, or only the new description? | `controlled-experiment` | an answer for one new champion |
