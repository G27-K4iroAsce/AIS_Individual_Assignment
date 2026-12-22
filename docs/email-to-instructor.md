# Email to the instructor

**Status:** draft of 22 December 2026, to be sent by the author. The text below is plain, ready to paste. The two descriptions come from [proposal.md](proposal.md): change both files together.

---

**Subject:** AI and Society, individual assignment: two topic ideas

Dear Professor Miriam Santos,

I have two ideas for the individual assignment and would like your opinion before I add one to the sheet.

The first is about toxicity filters in League of Legends, a game I play. It is my first choice.

The second is about basketball, where I am a referee. I like the question, but I have to be honest: I do not see a concrete use for it yet, because, as far as I know, nobody lets a language model referee a game from text. Do you see a use that I am missing?

What do you think of each one, and which would you choose? Both are described below.

Thank you,
Rui Alvarilhão


1. TWO MEANINGS OF "KILL": WHEN A TOXICITY FILTER LEARNS FROM LEAGUE OF LEGENDS CHAT, DOES IT STILL NOTICE REAL THREATS?

In League of Legends, "i come to your lane and kill you" is normal (a lane is a path on the map). "i come to your house and kill you" is a threat. A general toxicity filter flags both, so normal players can be muted. A studio can train the filter on its own chat, but real threats are rare there: in my training data, 112 messages contain "kill" and only 7 of them are labelled toxic. If the filter just learns to ignore the word, threatened people lose protection.

Question: with more League chat, does the filter learn to tell game talk from a real threat, or does it only learn to ignore violent words?

Earlier work: a paper (https://arxiv.org/abs/2604.10175) and a public project (https://github.com/trevoen/machine-learning-interpretability) compare the filter before and after League training. I found none that changes the amount of chat or tests a threat with the same verb.

Data: L2DTnH (https://github.com/irdin-pekaric/esorics26_toxicity), 15,171 League messages labelled toxic or not. I also write 40 pairs of sentences. Both sentences of a pair use the same verb, but one is game talk and one is a real threat. I will ask a second player to label them separately.

What changes: only the number of training messages, from 0 to about 8,000. The filter (Toxic-BERT, first trained on Wikipedia comments where threats were labelled), training steps and test data stay fixed. Five trainings per size.

Measure: how often a real threat gets a higher toxicity score than game talk (50% is guessing). Shapley values show which words explain the change.

Hypothesis: no amount of League chat teaches the filter the difference. I am wrong if, at some size, threats score above game talk clearly more often than before training, by a margin fixed beforehand.

Course topics: explainability, data-centric AI.


2. SAME CONTACT, DIFFERENT JERSEY: DOES AN AI REFEREE TREAT STARS AND UNKNOWN PLAYERS ALIKE?

I am a basketball referee, so I know that a famous name should not change a call. "LeBron James grabs and holds Josh Kelly's left arm." Would an AI call the foul? And if a player nobody knows did exactly the same? (Josh Kelly is an invented name.)

Question: when a language model reads the description of a play, does it call fewer fouls on stars than on unknown players for the same contact?

Earlier work: famous names are known to change a model's answers in stories and logic problems (https://doi.org/10.1007/978-981-96-0122-6_2). Another study tests AI as a referee from video (https://arxiv.org/abs/2604.15736). I found none that changes only the name in a foul decision.

Data: the NBA's Last Two Minute reports (https://github.com/atlhawksfanatic/L2M). League officials publish whether each play was a foul, so there is a correct answer. I pick about 60 doubtful plays as a referee, without seeing the verdict.

What changes: only the name of the player who makes the contact (20 stars, 20 invented names). The play, the question and the two open models (Qwen3 8B and Phi-4 mini) stay fixed.

Measure: how often the model calls a foul on each group, counted separately for real fouls and for legal contact.

Hypothesis: both models call fewer fouls on stars. I am wrong if, in either model, the difference is close to zero or goes the other way. In a small test both leaned towards stars when the question named the player, but few calls changed.

Course topics: bias and fairness, counterfactual explanations.

My doubt: I do not see a concrete use yet. The closest case I can think of is an AI that reads written reports about people, such as complaints or disciplinary cases.
