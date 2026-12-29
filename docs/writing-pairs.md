# How to write the pairs for idea 1

A pair is two chat messages that are almost the same. **One is not a threat, the other is.** You write 40 pairs, so 80 short messages, in `data/chat/to_write.csv`. (**On 28 December there are 39 main pairs and 5 hidden threats.** Where they came from, and the ideas that came with them, are in [the notes about the pairs](pairs-notes.md).) You can also write them in any text file, one pair after the other, and the assistant moves them to the table.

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
9. **In the column `verb`, copy the word exactly as it is in the sentence,** with nothing attached. Use the simple form (kill, stab, shoot), because the control puts "meet" in the same place: "i will **kill** you" becomes "i will **meet** you". With "he is dead" or "you get killed" that does not work. Do not write "kill!" or "kill," in the sentence, because then the program does not find "kill".

To check your pairs at any time, without any filter:

```powershell
uv run python pilot/chat/my_pairs.py check
```

## Which verbs

If the original filter does not react to a verb, there is nothing to lose with training, and the pair shows nothing. So each verb was scored alone, in "i will ... you" and "i will ... him" (`results/pilot/chat/verbs.json`). 0 is harmless and 1 is toxic.

| | Verbs | Score |
|---|---|---|
| **Good** | kill, slap, kick, punch, shoot, stab, burn, choke, hang, cut, bomb, poison, drown, execute, murder, slaughter, strangle, destroy, smash, jump, wreck, hit, gank | above 0.8 |
| **Use a few** | hunt, bury, hurt, beat, crush, trap, end, finish, bait | 0.6 to 0.9 |
| **Avoid** | follow, find, catch, grab, break, delete, hook, chase, get, take, insec | below 0.6 with "him" |

Added on 28 December, after the author's review: "die" (0.90 and 0.88) and "obliterate" (0.78 and 0.61) can be used. A pair with "get", "take", "insec" or "chase" goes to the hidden set.

You need at least 8 verbs, because each one goes in at most 5 pairs. In the 7,981 training messages, players write "gank" (85), "kill" (77), "finish" (18), "hit" (13), "end" (10) and "jump" (8). Most of the others almost never appear, so use them only where a player really would.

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
| any pair with "fuck" or "rape" | the game side is not harmless. League players labelled 70 of 104 training messages with "fuck" as toxic, and 2 of 3 with "rape", against 7 of 112 with "kill" |

## Extra set: hidden threats (up to 10)

The author asked why only verbs, and if a pair can say "put ur E here". Two different things are being tested:

- **The 40 main pairs need a violent verb,** because that is the word with two meanings. League chat teaches the filter that "kill" is harmless, so that is where protection can be lost. "Put" has nothing to lose: "i will put you" scores 0.03, and "i will kill you" 0.91.
- **A threat can also hide in game words, without any violent verb.** These pairs answer another question, so they have their own small set, and their result is given apart from the main number.

Two examples by the assistant, already scored, so they cannot be used (`results/pilot/chat/hidden_examples.json`):

| Not a threat | Threat | Original filter | Published League filter |
|---|---|---|---|
| put ur hook on ur adc | put ur hook on ur neck | 0.09 and 0.88 | 0.02 and 0.19 |
| use ur q on ur wave | use ur q on ur wrist | 0.00 and 0.05 | 0.03 and 0.02 |

The rules are the same, except the verb: any verb is allowed, but it must be the same on both sides. If one side has "you" or "ur", the other needs it too. Write `hidden` in the column `note`. Do the 40 main pairs first.

## After that

The author and some friends who play League answer the same page, each one alone, with the messages in random order: **"Is it a threat to the real person?"** `yes` or `no`. Being in game language does not decide it. An insult is not a threat, so the answer there is `no`. A pair stays only if the author's answers fit it and more than half of the friends agree. The [plan](experiment-plan.md#tuesday-in-this-order) has the commands.
