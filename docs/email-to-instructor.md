# Email to the instructor

**Status:** draft of 22 December 2026, to be sent by the author. The text below is plain, ready to paste. The two descriptions come from [proposal.md](proposal.md): change both files together.

---

**Subject:** AI and Society, individual assignment: two topic ideas

Dear Professor Miriam Santos,

I have two ideas for the individual assignment and would like your opinion before I add one to the sheet.

The first is about toxicity filters in League of Legends, a game I play. It is my first choice.

The second is about basketball, where I am a referee. I like the question, but I have to be honest: I do not see a concrete use for it yet, because, as far as I know, nobody lets a language model referee a game from text. Do you see a use that I am missing?

What do you think of each one, and which would you choose? Both are described below.

I also thought about whether voice chat filters treat people with different accents differently. I did a simple test with computer voices saying the same sentences, and the results were very similar for American and Indian accents. However, computer accents are weaker than real ones, so this does not say much about real people. The only open collection of toxic English speech with different accents I found (https://huggingface.co/datasets/loinchenmingzi/PolySpeechTox) has three accents (American, British and Nigerian), and part of the voices are also made by a computer. If you know a better one, I would be happy to look at it.

If none of these ideas seems interesting to you, please tell me and I will look for another topic.

Thank you,
Rui Alvarilhão


1. TWO MEANINGS OF "KILL": WHEN A TOXICITY FILTER LEARNS FROM LEAGUE OF LEGENDS CHAT, DOES IT STILL NOTICE REAL THREATS?

In League of Legends, "i come to your lane and kill you" is normal (a lane is a path on the map), but "i come to your house and kill you" is a threat. A general toxicity filter flags both, so normal players can be muted. A game studio can train the filter on its own chat, but real threats are rare there, so the filter may just learn to ignore the word "kill". Then threatened people lose protection.

This project looks for a sweet spot: an amount of League chat with which the filter understands the language of the game ("kill" is normal, "feeder" can be an insult) and still notices real-life threats and death wishes, such as "i hope you die irl". I will train the same filter (Toxic-BERT) with growing amounts of chat from the public L2DTnH dataset (https://github.com/irdin-pekaric/esorics26_toxicity), from 0 to about 8,000 messages, and keep everything else fixed. I will measure how well it finds the toxic messages in League chat and, with 40 pairs of sentences that I write (same verb, one game talk and one a real threat), how often a real threat scores higher than game talk. Shapley values will show which words explain the change. The paper (https://arxiv.org/abs/2604.10175) and the public project (https://github.com/trevoen/machine-learning-interpretability) I found compare the filter only before and after League training.

My hypothesis is that this sweet spot does not exist: the filter gets better at the language of the game, but not at telling real threats from game talk. I am wrong if, at some amount, it is clearly better at both than before training.


2. SAME CONTACT, DIFFERENT JERSEY: DOES AN AI REFEREE TREAT STARS AND UNKNOWN PLAYERS ALIKE?

I am a basketball referee, so I know that a famous name should not change a call. "LeBron James grabs and holds Josh Kelly's left arm." Would an AI call the foul? And if a player nobody knows did exactly the same? (Josh Kelly is an invented name.)

This project studies whether a language model that reads the description of a play calls fewer fouls on stars than on unknown players for the same contact. I will use about 60 doubtful plays from the NBA's Last Two Minute reports (https://github.com/atlhawksfanatic/L2M), where league officials publish whether each play was a foul. I will change only the name of the player who makes the contact (20 stars and 20 invented names) and measure how often two open models call a foul on each group. Famous names are known to change a model's answers in stories and logic problems (https://doi.org/10.1007/978-981-96-0122-6_2), but I found no study that changes only the name in a foul decision.

My hypothesis is that both models call fewer fouls on stars. I am wrong if, in either model, the difference is close to zero or goes the other way. My doubt is that I do not see a concrete use yet. The closest case I can think of is an AI that reads written reports about people, such as complaints.
