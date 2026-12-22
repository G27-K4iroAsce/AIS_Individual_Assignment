# The ideas, tested: start here

Written in the night of 22 December 2026. One page per idea. Each starts with what was downloaded, then an example, the report, and a plan with dates, skills and agents.

## Chosen on 22 December

The author chose [idea 1](1-game-talk-or-threat.md), with a sharper question: with more League chat, does the filter learn that "kill" has two meanings, or does it only stop reacting to the word? [Text for the instructor](../proposal.md). [Every idea and question so far](all-ideas.md), in one page.

The rest of this page is what was recommended before that choice.

## Recommendation

**Propose [idea 6](6-same-contact-different-jersey.md). Keep [idea 5](5-referees-mistakes.md) as back-up.** Seven AI agents debated the ideas. All six speakers put idea 1 first, but that was before idea 6 was tested. After the tests, the moderator chose idea 6, with idea 5 as back-up, and an agent that marked both with the course rubric also put idea 6 first (13 to 18 points of 20, against 12 to 16.5). These are estimates by AI agents. Idea 5 got a second, stronger question after the verdict, so the two are now close.

[Idea 1](1-game-talk-or-threat.md) is still good, but it needs 40 pairs of short messages written by you, a second player to label them, and may end with "we cannot tell".

| | Idea | Tested? | What came out | Verdict |
|---|---|---|---|---|
| [6](6-same-contact-different-jersey.md) | Same contact, different jersey | yes, 2 models | Asked about a named player, both lean towards stars for the same contact. The effect on actual calls is small on ordinary plays, and still has to be tested on doubtful ones | **first choice** |
| [5](5-referees-mistakes.md) | Referees' mistakes, and the tools that should find them | yes | The AI learns the referees' habits. A label-cleaning tool finds random mistakes well and the referees' own hardly at all | **back-up** |
| [1](1-game-talk-or-threat.md) | Game talk or real threat? (yours) | yes, new training | League training teaches insults. For threats it is unclear | only if you prefer writing chat sentences |
| [2](2-explain-a-ban.md) | Explain a ban with XAI (yours) | earlier | Works for single cases | half a page inside idea 1 |
| [3](3-teach-the-champions.md) | Teach the filter the champions (yours) | small test | Ten pairs are too few to tell | future work, noted as an update of the model |
| [4](4-voice-filter-accents.md) | Voice filter and accents | yes | No clear average accent gap | dropped |
| [8](8-who-lost-the-game.md) | Who lost us the game? | yes | The tool marks supports down in wins too, so it is not only blame | dropped |
| [7](7-athletic-or-intelligent.md) | Athletic or intelligent? | no | | dropped |
| [9](9-five-smaller-ideas.md) | Five smaller ideas | no | | dropped |

## What only you can decide

From 23 to 27 December, would you rather read about 300 plays as a referee, or write 40 pairs of chat messages? To try the first, make a call on five plays and compare with [the answers](../../data/plays/try_five_answers.md). The first is idea 6, the second is idea 1.

## While you wait for approval

The instructor may answer late at this time of the year, and there are no extensions.

1. Send the proposal on 23 December, with idea 6 first and idea 5 as second option.
2. Start the work by hand on the same day. For idea 6 that is `data/plays/to_read.csv`. Idea 5 has its own list of 50 plays, `missed.csv`, in the same folder.
3. If there is no answer by 27 December, send a short message to the instructor and go on.
4. If idea 6 is refused, change to idea 5 (its page says how, with dates). Its tests are already done.

## Also here

- [The debate](../debates/2026-12-22-topic.md): what each agent said, the votes and the verdict.
- [How to write the pairs](../writing-pairs.md): examples and rules for the sentences of idea 1.
- [The second debate](../debates/2026-12-22-language.md): your question about League language against normal language. A public project already did it as worded, but it led to a sharper question for idea 1.
- [Error log](../error-log.md): what was wrong in the tests, who found it and how it was fixed. Two things I told you before you slept were wrong: the big accent gap (it compared two speech engines) and "the League filter misses most threats" (it compared two different alarm levels).
- [Sources](../sources.md): every dataset, model and tool, with links and licences.

## Everything on your computer from this project

The data is in `data/raw/` (160 MB) and the models are in `models/` (about 10 GB). Neither goes to GitHub.

| Used in | Download | Size |
|---|---|---|
| 1, 2, 3 | League chat with labels | 2 MB |
| 1, 2, 3 | Toxic-BERT and its League version | 438 MB each |
| 5, 6 | NBA Last Two Minute reports | 39 MB |
| 3, 6 | Qwen3 8B | 5.0 GB |
| 3, 6 | Phi-4 mini | 2.5 GB |
| 3, 6 | llama.cpp, the program that runs those two | 78 MB |
| 4 | Roblox voice filter, version 2 | 481 MB |
| 4 | Two packs of Piper voices | 77 MB each |
| 4 | Whisper, speech recogniser | 464 MB |
| 4 | Speech Accent Archive, 12 recordings | 6 MB |
| 8 | League ranked matches | 12 MB |

If you need space: once the topic is approved, the models of the ideas you did not choose can be deleted. They can be downloaded again.
