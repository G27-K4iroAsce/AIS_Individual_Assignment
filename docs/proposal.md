# Proposals

**Status (28 December 2026):** the author sent both by email, with League of Legends as the first choice. The instructor accepted the League topic (answer received on 29 December). It still has to be pasted into the shared sheet. The email is in [email-to-instructor.md](email-to-instructor.md).

# 1. League of Legends (first choice)

## Title

Two meanings of "kill": when a toxicity filter learns from League of Legends chat, does it still notice real threats?

## Description

In League of Legends, "i come to your lane and kill you" is normal (a lane is a path on the map), but "i come to your house and kill you" is a threat. A general toxicity filter flags both, so normal players can be muted. A game studio can train the filter on its own chat, but real threats are rare there, so the filter may just learn to ignore the word "kill". Then threatened people lose protection.

This project looks for a sweet spot: an amount of League chat with which the filter understands the language of the game ("kill" is normal, "feeder" can be an insult) and still notices real-life threats and death wishes, such as "i hope you die irl". I will train the same open filter (for example, Toxic-BERT) with growing amounts of chat from the public [L2DTnH dataset](https://github.com/irdin-pekaric/esorics26_toxicity), from 0 to about 8,000 messages, and keep everything else fixed. I will measure how well it finds the toxic messages in League chat and, with 40 pairs of sentences that I write (same verb, one game talk and one a real threat), how often a real threat scores higher than game talk. Shapley values will show which words explain the change. The [paper](https://arxiv.org/abs/2604.10175) and the public project I found compare the filter only before and after League training.

My hypothesis is that this sweet spot does not exist: the filter gets better at the language of the game, but not at telling real threats from game talk. I am wrong if, at some amount, it is clearly better at both than before training.

# 2. Basketball

## Title

Same contact, different jersey: does an AI referee treat stars and unknown players alike?

## Description

I am a basketball referee, so I know that a famous name should not change a call. "LeBron James grabs and holds Josh Kelly's left arm." Would an AI call the foul? And if a player nobody knows did exactly the same? (Josh Kelly is an invented name.)

This project studies whether a language model that reads the description of a play calls fewer fouls on stars than on unknown players for the same contact. I will use about 60 doubtful plays from the NBA's [Last Two Minute reports](https://github.com/atlhawksfanatic/L2M), where league officials publish whether each play was a foul. I will change only the name of the player who makes the contact (20 stars and 20 invented names) and measure how often two open models call a foul on each group. Famous names are known to change a model's answers in [stories and logic problems](https://doi.org/10.1007/978-981-96-0122-6_2), but I found no study that changes only the name in a foul decision.

My hypothesis is that both models call fewer fouls on stars. I am wrong if, in either model, the difference is close to zero or goes the other way. My doubt is that I do not see a concrete use yet. The closest case I can think of is an AI that reads written reports about people, such as complaints.

# Comments from the instructor and decisions

- **28 December 2026:** no answer yet to the email. The author decided to go on with the League topic as if it were accepted.
- **29 December 2026:** she accepted the League topic and likes the framing. Two suggestions:
  1. **Look at types of harmful messages,** or at insults against threats. Done until now: threats against game talk, threats against toxic League messages, and two threats hidden in game words. Not done: types of threats, and insults against threats with a set of insults made for it. Anything added now comes after the results and must be marked like that.
  2. **Define the sweet spot better,** with criteria for success and failure set before the results. Done: the author chose the margin of 0.10 on 29 December at about 04:20, before any score ([rules](experiment-plan.md#three-possible-answers-fixed-before-any-score-is-seen)). The report has to explain it clearly, and why 0.10.
