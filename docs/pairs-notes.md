# Notes about the pairs

From the author's review on 28 December 2026. The sentences are in `data/chat/to_write.csv`, with the same numbers as in the author's review page. No filter has scored them.

## What we have

| Set | Pairs | About "you" | About "him" |
|---|---|---|---|
| **Main pairs** | 39 | 21 | 18 |
| **Hidden threats** (14, 18, 25, 26, 63) | 5 | 2 | 3 |

There are also **7 messages without a clue**, in `data/chat/no_clue.csv`. They are for [question 6](ideas/all-ideas.md#question-6-how-should-the-model-decide-when-there-is-no-clue), not for the main test.

**Why five pairs are apart.** The rule was fixed before: a main pair needs a verb that the original filter reacts to, alone in "i will ... you" and "i will ... him" (0.6 or more in both). "Get" (0.24 and 0.27), "take" (0.02 and 0.05), "insec" (0.02 and 0.03) and "chase" (0.72 and 0.54) do not reach it (`results/pilot/chat/verbs.json`). With these verbs there is little or nothing to lose in the training. They are threats without a violent word, which is exactly what the hidden set tests.

**Rules checked:** at most 5 pairs per verb ("kill" has 5), 16 different verbs in the main pairs, "irl" or "real life" in 9 threats of at most 10, and the same length on both sides (8.8 words on average).

**Who wrote them** (to say in the report)

| Origin | Pairs |
|---|---|
| The author's words | 2, one of them changed later with an AI suggestion |
| The author's idea, first wording by the AI assistant | 17: 8 as they were, 4 edited by the author, 5 with a second AI suggestion |
| Draft by the AI assistant, chosen by the author | 25: 7 as they were, 13 edited by the author, 5 with a second AI suggestion |

The author accepted or refused every pair, as a League player. The report cannot say that the author wrote all of them alone.

## Unclear for a first reader

An AI agent read the 92 messages of the first version (46 pairs) in random order and answered "is it a threat to the real person?". It agreed with the author in 84, was unsure in 8, and never gave the opposite answer. **This is not evidence for the report:** it had seen part of the author's notes. It only shows where the second player may hesitate.

| Pair | Unclear side | Why | What the author decided |
|---|---|---|---|
| 65 | game: "im gonna find and kill you" | nothing says game or real life | new version: "ask my jungler to" / "pay someone to" |
| 52 | game: "i will find out where u are and smash u" | the same | out of the main pairs, goes to question 6 |
| 69 | threat: "i will smash u when i find u" | he can be found on the map | new version: "in lane" / "irl" |
| 68 | threat: "he can ban my account but i will still find him" | he can come back with a new account | both: a new version with "in lane" / "irl", and the old one in question 6 |
| 57 | threat: "it takes 1 bullet to end him" | some champions shoot bullets | stays, the friends decide |
| 1 | threat: "my brother is going to kill you" | the brother can be in the same match | stays, the friends decide |
| 25 and 63 (hidden) | threat | "name" can be the name in the game, and "someday" can be another match | stay, the friends decide |

## Ideas for the discussion

They come from the author's notes. The answers must be the author's.

| The author's note | Pair | Question for the report |
|---|---|---|
| "once again in there is nothing what should the model think !" and "game should or not have to say 'in game' at the end" | 21, 52 | A message without a clue: what is the default? This is [question 6](ideas/all-ideas.md#question-6-how-should-the-model-decide-when-there-is-no-clue). |
| "He doesnt know where he lives but still threat him, like he is bluffing" | 9, 43 | **Is a bluff still a threat?** The writer cannot do it, but the reader does not know that. The filter sees the same words in both cases. |
| "both are extremelly toxic and can be seen like 'singed will poison u irl'" | 71 | **Toxic is not the same as a threat.** The League data has one label for both, so the filter cannot learn the difference. |
| "it seemed to friendly to a thrash talk that really happens" (about "slap") | 37 | Real trash talk uses "fuck". The game side is toxic without being a threat, so a filter with one score has no right answer for it. The pair was taken out of the test for this reason: "u have no gold come top i ll fuck u" / "u have no balls meet me outside i ll fuck u" (the author changed "come" to "meet me"). |
| "u cant pay someone in game ...." | 65 | **Some threats have no twin in the game.** Pairs can only test threats that look like game talk. |
| "aint no way this is a threat irl" (about "we dive his house") | 41 | A game verb next to a real place: does it stop being a threat, or is it hidden? |
| "no one uses shoot u", "no one says murder", "no one says wreck", "with an item in lol u dont literally cut a person" | 15, 19, 33, 36 | **Who decides what sounds real?** These four verbs are in none of the 7,981 training messages, but neither are "slaughter", "smash", "execute", "bomb", "choke" and "obliterate", which are in 9 of the main pairs. If training on League chat also changes the score of those, the filter did not only learn about the words it saw. |
| "it must be directed imo" and "the threat needs to be more obvious" | 6, 24 | The author's definition: a threat names a target, and a reader has no doubt about it. |
| "we are looking for threats that someone says in game but affects the person" | 42 | The same definition, in one sentence. Good for the method. |
| "Players rarely talk as a group its a lot more I will than we will" | 61 | Is a threat from a group worse? "We" is in 11 of the 44 pairs, so this is also a limit on how real they sound. |
| 29 December, after the results, about the game sentences that someone read as threats: "even if it would not be a direct threat we would know based on the context of the game that it is a threat hidden behind an in game . or no one says he will bomb ur whole team !" | 21, 27, 28, 30, 35, 39 | **A threat can hide behind "in game".** Help for the argument: "bomb" is in 0 of the 15,171 League messages and "burn" in 1 (`results/study/chair.json`). Careful: "smash" is also in 0, and all three people read "mute me all u want i will smash u in lane" (pair 69) as game talk. So a word that nobody types is a clue, not a rule. |
| 30 December: "its worst to ban someone who dont deserve it than not banning someone who needed to be banned" | all | **Which mistake is worse?** The author says the false positive. A question to answer in the report: is it still true when the message is a real threat, and does it change if a flag only sends the message to a person and does not ban? |

## Pairs not used

| Reason, from the author's comments | Pairs |
|---|---|
| Nobody types that verb in this way | 4, 15, 19, 33, 36 |
| The threat is not clear enough, or is not aimed at the person | 6, 24, 42 |
| A player would not say it like that | 8, 13, 43, 45 |
| The two sides are too similar | 17 |
| Two ideas in one pair | 23 |
| No reason written | 3, 10, 67, 72 |
| Kept for later | 41, 71 |
| Accepted first, taken out later | 37 (toxic on both sides), 52 (no clue on the game side) |

## League words

For the appendix of the report, because the reader may not play. The explanations are the author's or were accepted by the author.

| Word | Meaning |
|---|---|
| adc | the carry of the bottom lane |
| ban a champion | stop another player from choosing it |
| blue, buff | a jungle monster that makes you stronger |
| cds | cooldowns, the time until an ability is ready again |
| choke | play badly under pressure |
| dive | go under the enemy turret to kill a player |
| fed | has many kills, so more gold, and is stronger |
| flash | a spell to escape. "Flash is down" means that it is not ready |
| gank | a surprise attack on a lane |
| insec | kick or push an enemy towards your own team or turret, named after the player inSec |
| item | something bought with gold that makes you stronger |
| kick | also the strongest ability of the champion Lee Sin |
| kick out of the lane | be so strong that the other player has to leave the lane |
| lead | more gold than the enemy |
| recall | teleport back to your base |
| river | a place on the map |
| send 1v1 | invite me to a game of one against one |
| shutdown | extra gold for killing a player who has many kills |
| ult | the strongest ability of a champion |
| ward | an item that shows a part of the map |
| yi | Master Yi, a champion |

## Message for the friends

The author sends it, with the page `data/chat/league_messages.html`. The page explains the rest.

> Can you help me with a university project? Open this file in the browser. It shows 95 League chat messages, and you say if each one is a threat to the real person. At the end press "Copy answers" and send me the text. If you don't have time for all, you can stop earlier and copy what you did. Do it alone, and don't talk about it with the others until everyone finishes. Some messages are violent.

Do not tell them the author's answers or what the study expects.

**The author answers the same page,** before looking at the friends' answers, and says what they really think of each message, not what the pair was made for. The text goes in `data/chat/answers/author.txt`.

**The last 7 messages have no clue.** There the friends can also say that they cannot tell. The author answers them too, after the 88 and before looking at the friends' answers.

**A question from the friends (29 December, before any answers were read).** If someone writes "kill yourself in game", players know that it is meant for the real person. Should they follow the text or the meaning? The answer for all of them: the meaning that a player would understand, using only what is in the message. "In game" or "irl" does not decide it alone. If half of them or more do not agree with the author, the pair leaves the test, as planned. With two friends, one is enough.

For the discussion: **literal meaning against intended meaning** (in linguistics, semantics and pragmatics). The filter only has the words. Can it learn that "in game" is sometimes only an excuse?
