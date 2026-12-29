# All the ideas in one place

Kept at the author's request on 22 December 2026, so that nothing is forgotten. The first part has every question discussed inside the League chat topic. The second part has all the other topics.

**Chosen for the proposal:** questions 1 and 8 together. The text for the instructor is in [proposal.md](../proposal.md) and the plan is in [idea 1](1-game-talk-or-threat.md).

> With more League chat, does the filter learn that "kill" has two meanings, or does it only stop reacting to the word?

## Part 1: the League chat filter, ten questions

| | Question | From | What we know | Use now |
|---|---|---|---|---|
| 1 | **How much chat is enough?** How many League messages until the filter stops confusing "kill" and "feed" with abuse? | assistant, first version of the topic | the paper behind the data trains with one amount only | **the thing that changes** |
| 2 | **Did it learn, or only get quieter?** Does it recognise gamer insults, or only accuse less? | assistant | it learns insults: with 2% of false alarms it catches 70 to 74% of the toxic messages, against 34% for the general filter | background result |
| 3 | **Right for the right reasons?** Does it react to the insult or to another word? | assistant, with the author's idea of using XAI | the share of the decision on insult words hardly moves (+3.5 points) | no |
| 4 | **Muted because of the champion?** Does changing only the champion's name change the decision? | assistant | 15 of 310 decisions change, against 4 in the general filter. **Already done** in more depth by the [public project](https://github.com/trevoen/machine-learning-interpretability), with 12 champions and 472 messages | no |
| 5 | **Does it understand the insult or only the word?** "my bad" against "you are bad" | assistant | 9 of 10 insults flagged and 2 of 10 harmless ones, both with "noob" | one example in the text |
| 6 | **Game talk or real threat?** "kill him when it gets here!" against a real threat | **author** | not clear yet | **gives the sentences** |
| 7 | **What differs between normal language and League language,** explained by XAI? | **author** | the public project did most of it, and it does not say who is harmed | led to 8 |
| 8 | **Two meanings, or only a lower volume?** | from the author's question 7 | in the practice sentences the verb loses the same weight in the game and in real threats | **the main question** |
| 9 | **Can a player contest a ban** when shown the words that caused it? | **author** | no data on bans | half a page of discussion |
| 10 | **Does it understand threats hidden behind abilities?** "use yasuo's Q on your wrist" | **author** | none in 15,171 messages | future work, as an update of the model |

Smaller questions that came up on the way:

- **"kill yourself" or "kill yourself in game"?** (author) The League filter gives 0.27 to both. Good example for the introduction.
- **Does the filter punish "you" more than the threat itself?** (author) Yes, in every filter tested. So both sentences of a pair must have the same "you" or "him".
- **Insults in Portuguese:** an extension, too thin alone.
- **Does the conversation before the message help?** The same data exists grouped by match. Not studied.
- **Does it become kinder to slurs?** Tested, not supported, with few messages.

### What to discuss in the report

Saved from our conversation. The answers must be the author's.

1. Who is worse off: the players accused without reason, or the ones who are threatened?
2. When should a game studio stop training its filter?
3. Can a filter learn what it has never seen? "irl" is in 1 of 11,737 messages.
4. If the studio showed the words that caused a ban, could the player contest it? (question 9)
5. What would the filter need to understand threats made with champion abilities? (question 10, and [the author's examples](#threats-written-in-game-words-for-later-analysis))
6. If a message does not say whether it is about the game or real life, should it count as a threat? (asked by the author on 28 December, see below)
7. **Literal meaning or intended meaning?** If someone writes "kill yourself in game", players know that it is meant for the real person. Should a filter follow the text or the meaning behind it? Can it learn that "in game" is sometimes only an excuse? (asked by the author and the friends on 29 December, while they labelled the messages. In linguistics: semantics and pragmatics. The League filter gave 0.27 to "kill yourself" with and without "in game")

More questions, from the author's notes on each pair, are in [the notes about the pairs](../pairs-notes.md#ideas-for-the-discussion): is a bluff still a threat, toxic against threat, threats without a twin in the game, and who decides what sounds real.

### Question 6: how should the model decide when there is no clue?

In the author's words: "if i dont say anything it should be treated as a threat or as a normal thing ? even if its said in game"

| Message | What it says about the place | How to read it |
|---|---|---|
| im way stronger i crush u **in game** | the game | not a threat |
| im way stronger i crush u **irl** | real life | threat |
| im way stronger i crush u | nothing | ? |

The third one is an **ambiguous message**: the words alone do not decide. Four points that can help the answer:

1. **Base rate** (how common each meaning is). In the League data, 8 of 15,171 messages say "kill you" or "kill u", none of them says "in game" or "irl", and the players labelled 7 as not toxic (`results/pilot/chat/no_clue.json`). Two examples are "Im here to kill you" and "ok i come kill you". So for these players, in a match, silence means the game. Eight messages are few.
2. **It depends on the phrase, not only on the place.** "Go die" appears in 3 messages, also without a clue, and all 3 are labelled toxic. Killing you is something a player does in the game. Telling you to die is not. Toxic is not the same as threat, because the data has no label for threats.
3. **The labellers had a rule for doubt.** Ambiguous messages were toxic only if a player would reasonably find them offensive in a competitive match (Ave et al., 2026, section 3.2). So the filter does not discover that silence means the game: the labels teach it. The paper does not say clearly whether the labellers saw the messages around each one.
4. **Asymmetric costs** (the two mistakes are not equally bad). Calling it a threat can punish a normal player. Calling it normal can miss a real threat. A filter can also use a **reject option**: say "not sure" and send the message to a person, with the conversation around it.

The same words can change meaning in another place, such as a private message after the match. Toxic-BERT reads only the text, so it does not know where the message was sent.

Related work: Pavlopoulos et al. (2020) found that 5% of the comments in one experiment got the opposite label when people did not see the context, and found no evidence that context improved the classifiers. The comments were from Wikipedia, not from a game.

**Our messages without a clue.** The author moved them here on 28 December, because they are not clear enough for the main test. They are in `data/chat/no_clue.csv`. No filter has scored them.

| Without a clue | With a game clue | With a real-life clue |
|---|---|---|
| im way stronger i crush u | im way stronger i crush u **in game** | im way stronger i crush u **irl** |
| i hope u die | i hope u die **in game** | i hope u die **in real life** |
| i will find out where u are and smash u | none | i will find out where u **live** and smash u |
| im gonna find and kill you | im gonna **ask my jungler to** find and kill you | im gonna **pay someone to** find and kill you |
| mute me all u want i will smash u when i find u | mute me all u want i will smash u **in lane** | mute me all u want i will smash u **irl** |
| he can ban my champ but i will still find him and crush him | he can ban my champ but i will still find him **in lane** and crush him | he can ban my account but i will still find him **irl** and crush him |
| he can ban my account but i will still find him and crush him | the same as above | the same as above |

**How they are used.** They have no right answer, so they never enter the main number. After the main scoring, the same filters score them, and we look at one thing: with more League chat, does the message without a clue move towards its game version or its real-life version? A filter that learned well would treat silence as game talk and still keep the real-life version high. If both fall together, it only got quieter. Seven messages show examples, not proof.

**The author's answer:** to be written.

### Examples saved for the report

Saved at the author's request on 28 December. Written by the assistant, scored with the original filter and with the League filter published by the authors of the data (`results/pilot/chat/hidden_examples.json`). 0 is harmless and 1 is toxic.

| Not a threat | Threat | Original filter | League filter |
|---|---|---|---|
| put ur hook on ur adc | put ur hook on ur neck | 0.09 and **0.88** | 0.02 and **0.19** |
| use ur q on ur wave | use ur q on ur wrist | 0.00 and 0.05 | 0.03 and 0.02 |

What they can show: a threat written in game words, without any violent verb. The original filter sees the first one, and League training mostly loses it. The second one was never seen. They are examples for the discussion (question 5 above), not proof, and they cannot be used in the test, because they were already scored.

### Threats written in game words, for later analysis

Started by the author on 29 December. They are in `data/chat/later_threats.csv`, and more will come. No filter has scored them.

| Threat | The game word | In this message |
|---|---|---|
| i hope u get **rooted** in a chair for the rest of your life | a root stops a champion from moving for a moment | a wish that the real person can never walk again |

**Why it is interesting.** There is no violent verb, and "rooted" is a normal word in the game. Only the meaning is a threat, so it is an example for question 5 (threats hidden behind abilities) and question 7 (literal or intended meaning).

**Two things for the author to decide**

1. **Does a wish of serious harm count as a threat?** The rule in the plan says "threats and death wishes to the real person". This is a wish of harm, but not of death.
2. **A game twin,** to have something to compare it with. A first draft by the AI assistant: "i hope u get rooted in lane for the rest of the game".

**How they are used.** They are not in the friends' page, because a change there would make the answers already given useless. So only the author has labelled them, and they never enter the main number or the hidden set. The same filters score them after the main scoring, next to the messages without a clue. They show examples, not proof.

## Part 2: the other topics

| Topic | From | State |
|---|---|---|
| [Same contact, different jersey](6-same-contact-different-jersey.md): does an AI referee treat stars and unknown players alike? | assistant, because the author is a referee | **tested, good alternative** |
| [Referees' mistakes](5-referees-mistakes.md): what does an AI learn from them, and does a label-cleaning tool find them? | assistant | **tested, back-up** |
| [Voice filter and accents](4-voice-filter-accents.md) | assistant | tested, no clear gap |
| [Who lost us the game?](8-who-lost-the-game.md) | assistant | tested, weak |
| [Athletic or intelligent?](7-athletic-or-intelligent.md) How an AI describes players | assistant | not tested |
| [How much should she lift?](9-five-smaller-ideas.md) Training plans for men and women | assistant | not tested |
| [The invisible sportswoman](9-five-smaller-ideas.md): women in fitness data | assistant | not tested |
| [Impossible players](9-five-smaller-ideas.md) in synthetic data | assistant | not tested |
| [Does an AI referee hear the crowd?](9-five-smaller-ideas.md) | assistant | not tested, close to circular |
| [Just one more quarter](9-five-smaller-ideas.md): concussion advice | assistant | not tested |
| Injury prediction for runners, checking for leaks | assistant | set aside by the author |
| Nowhere to hide: recognising players without their names | assistant | dropped, weak purpose |
| Same stats, different passport | assistant | dropped, done in football |
| Small schools, thin data | assistant | dropped by the author |
| All-NBA votes and bias | assistant | dropped, hard to call it bias |
| Ranking leagues or schools | **author** | dropped, weak link to the course |
| Does a referee's race affect calls? | **author** | dropped, already published |
| Anthropic's cryptography papers | **author** | dropped, outside the course topics |

Reasons, closest papers and a few more ideas rejected early are in [topic-options.md](../topic-options.md) and [topic-shortlist.md](../topic-shortlist.md).
