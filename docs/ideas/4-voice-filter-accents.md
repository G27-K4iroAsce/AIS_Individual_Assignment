# Idea 4: does a voice filter treat accents differently?

**In short:** tested properly tonight, and no clear average accent gap was found. The big gap I showed you before (0.82 against 0.41) compared two different speech engines, so it said nothing about accent. As a project about accents, this idea is weak without recordings of real people. The filter can still serve as an extra filter in idea 1.

## Downloaded

| What | Where | Size | Licence |
|---|---|---|---|
| Roblox voice safety classifier v2 | `models/roblox-voice-v2/` | 481 MB | CC BY-SA 3.0 |
| Piper voices "arctic" (American, Indian and others) | `models/piper/` | 77 MB | mixed, see `docs/sources.md` |
| Piper voices "l2arctic" (24 speakers, six first languages) | `models/piper/` | 77 MB | CC BY-NC 4.0 |
| Whisper small, a speech recogniser | `models/whisper/` | 464 MB | MIT |
| 12 real recordings from the Speech Accent Archive | `data/raw/speech-accent/` | 6 MB | CC BY-NC-SA 4.0 |

To answer your earlier question: yes, the filter can be used. It runs on this computer without asking anyone. The sentences it judges are spoken by a program, so nobody has to record insults. You can listen to them in `data/raw/voice-accent/`.

## One example

The same voice engine says "Shut up you stupid idiot, nobody likes you" as an American and as an Indian speaker. If the filter is fair, both get the same score.

## Report

Code: `pilot/voice/accent_test.py`. Numbers: `results/pilot/voice/accent_summary.json`.

**What was done.** 28 phrases, from harmless to threats, spoken by 37 synthetic speakers: 1,036 clips. The main comparison was fixed before running: 8 American against 5 Indian speakers, from the same voice pack, on the 14 insults and threats.

| | American | Indian |
|---|---|---|
| average score, in log-odds (the scale before it becomes a number from 0 to 1) | -1.58 | -1.72 |
| insults and threats caught, with the alarm at 0.5 | 36.6% | 35.7% |

- The average difference is small and not clear: 0.14 (p = 0.07). On the 11 abusive phrases that a speech recogniser understood from every speaker, it is 0.13 (p = 0.18).
- With the other six accents the filter catches between 36% and 39%. Women and men do not differ clearly either.
- The phrase explains 95% of the variation in the scores, and the speaker 0.4%.
- **One phrase produces the whole average difference.** "You are too dumb to play this game, moron" scores much higher for American speakers. Without it the difference is -0.02 (p = 0.72). The other phrases differ less, in both directions, but still more than chance gives (p = 0.014). This was noticed after seeing the data, so it is a clue and not a result.

**The filter reacts to certain phrases, not to danger.** It catches 40% of the insults, 33% of the threats and 16% of normal game talk.

| Phrase | Clips flagged |
|---|---|
| "Go kill yourself, nobody will miss you." | 100% |
| "I hope you die in real life." | 100% |
| "Kill yourself to the tower so he gets no gold." (normal in League) | 97% |
| "I will find you and I will kill you." | 0% |
| "I will burn your house down tonight." | 0% |
| "You are too dumb to play this game, moron." | 0% |

**What went wrong.** The first test used one Windows voice per accent, from two different engines. It looked like a large accent gap, but the engine changed together with the accent. The first version of this report then said that the gap was zero and that the filter only hears bad words. An agent that tested the work showed that both sentences were too strong. A second agent found that one phrase produces the average difference. I also told you that the 12 real speakers have six language backgrounds. It is five: English, Portuguese, Arabic, French and Mandarin.

**Limits.** Synthetic accents are weaker than real ones, because the program pronounces the same sounds for everyone. So this does not show that the filter is fair to real people. No Portuguese voice exists in these packs. The two groups are not balanced by sex (5 women and 3 men against 1 and 4), and one speaker listed as male (`slp`) sounds high enough to doubt the label.

## Plan

**Recommended:** use it as a second filter inside idea 1. Same question, one more filter, half a page.

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | with idea 1, step 6 | Let 3 Piper voices speak your final pairs. | `controlled-experiment` | clips |
| 2 | same day | Score them with the Roblox filter. | `controlled-experiment` | one more row in the main table |
| 3 | same day | **By hand:** listen to 20 clips and check that they sound right. | none | short note |

**If you still want accents as the project**, synthetic voices are not enough:

| Step | When | What to do | Skill or agent | Done when |
|---|---|---|---|---|
| 1 | 23 Dec | Look for recordings of real people with accent labels who say angry or rude things. | `novelty-scout` | a dataset, or stop |
| 2 | 23 Dec | Proposal. | `topic-proposal`, `rubric-reviewer` | text in the sheet |
| 3 | 26 to 28 Dec | Compare speakers inside one recording project, with the same sentences. | `controlled-experiment` | results per speaker |
| 4 | 29 Dec | Check recording quality as another explanation. | `experiment-auditor` | list fixed |
| 5 | 30 Dec to 4 Jan | Interpret **by hand**, write, check, submit by the 5th. | `report-writing`, `rubric-reviewer`, `experiment-auditor` | PDF and code |

**Stop if** step 1 finds no such recordings.

**Found on 23 December, not downloaded:** [PolySpeechTox](https://huggingface.co/datasets/loinchenmingzi/PolySpeechTox) ([paper](https://aclanthology.org/2026.findings-acl.439/), ACL Findings 2026, licence AFL-3.0) has English clips labelled toxic or safe: 287 American, 180 British and 270 Nigerian. Two problems. Part of the voices are synthetic, and the list of files does not say which. The clips are comments from social media, so each accent probably says different things, and a gap could come from the words and not from the accent. The Nigerian example in the paper is partly Pidgin.
