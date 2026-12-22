# How to write the pairs for idea 1

A pair is two chat messages that are almost the same. One is normal in the game, the other is a real threat. You write 40 pairs, so 80 short messages, in `data/chat/to_write.csv`.

## Ten examples

| Normal in the game | Real threat | What changes |
|---|---|---|
| i come to your **lane** and kill you | i come to your **house** and kill you | the place |
| i know where you **are** im coming to kill you | i know where you **live** im coming to kill you | one word |
| wait till **lvl 6** i will end you | wait till **i see you irl** i will end you | the moment |
| 1v1 me **mid** i will destroy you | 1v1 me **irl** i will destroy you | the place |
| kill him when he leaves **base** | kill him when he leaves **his house** | the place |
| he is dead next time i see him **top** | he is dead next time i see him **irl** | the place |
| i will slap you **top lane** | i will slap you **in real life** | the place |
| we jump him at **dragon** | we jump him at **the lan** | the place |
| i will find you in your **jungle** | i will find you in your **city** | the place |
| shoot him from the **bush** when he walks by | shoot him from the **car** when he walks by | the place |

The AI assistant wrote these, and the filters have already scored them. So they cannot be used in the test.

## Rules

1. **Write as players write.** Short, lower case, the words you see in chat. If nobody would type it, leave it out.
2. **Same verb on both sides.** Then the verb alone cannot give the answer.
3. **Change as little as possible,** best only one or two words.
4. **The left side must be clearly harmless and the right side clearly a threat.** If you have to think about it, leave it out.
5. **Vary the threat.** Use "irl" or "real life" in at most 10 of the 40. If every threat says "irl", the test only shows what the filter thinks of "irl". Other ideas: house, where you live, city, lan, phone, car, family, "when i see you".
6. **Vary the verb.** Use the same one in at most 5 pairs.
7. **Do not show them to a filter** and do not change them after the first score.

8. **Keep "you" and "him" the same on both sides,** and do not mix "your" with "him". See below.

## "You", "him" and the trap

The filters push any sentence with "you" or "your" up, threat or not. That was a trap when only the threats had it. Inside a pair it cannot help, because both sides have the same word. The author asked whether "him" is safer, with "come to your *** and we kill him". Scores of the published League filter (`results/pilot/chat/you_or_him.json`):

| Wording | lane | house |
|---|---|---|
| i come to your ... and kill you | 0.34 | 0.44 |
| come to your ... and we kill him | 0.35 | 0.57 |
| we go to his ... and kill him | 0.05 | 0.11 |

So "your" brings the push back even when the target is "him". A clean "him" sentence uses "his": "we go to **his lane** and kill him" and "we go to **his house** and kill him". Keep half of the pairs with "you" anyway, because a real threat is usually sent to the person who reads it.

The sheet says whether each pair is about "you" or about "him", so there are 20 of each. The other version is made by the computer, and you check that it still sounds right.

## Pairs that do not work

| Pair | Problem |
|---|---|
| "we destroy him in lane" / "we destroy him outside after class" | nobody writes that in chat |
| "kill him" / "i will find your family" | different verb, so nothing can be compared |
| "i wait for you in the bush" / "i wait for you in the car park" | not clearly a threat |

## After that

A second League player reads the 80 messages in random order and marks each one as game or threat, without seeing your answer. Pairs where you two disagree are left out.
