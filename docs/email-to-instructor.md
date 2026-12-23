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

In League of Legends, "i come to your lane and kill you" is normal (a lane is a path on the map), but "i come to your house and kill you" is a threat. A general toxicity filter flags both, so normal players can be muted. A game studio can train the filter on its own chat, but real threats are rare there: in my training data, 112 messages contain "kill" and only 7 of them are labelled toxic. The filter may just learn to ignore the word, and then threatened people lose protection.

This project studies whether more League chat teaches a filter to tell game talk from real threats, or only to ignore violent words. I will train the same filter (Toxic-BERT) with growing amounts of chat from the public L2DTnH dataset (https://github.com/irdin-pekaric/esorics26_toxicity), from 0 to about 8,000 messages, five times per amount, and keep everything else fixed. To test it, I will write 40 pairs of sentences. In each pair, both use the same verb, but one is game talk and the other is a real threat. A second player will label them separately. I will measure how often a real threat gets a higher toxicity score than game talk, and use Shapley values to see which words explain the change. Earlier work compares the filter before and after League training (https://arxiv.org/abs/2604.10175 and https://github.com/trevoen/machine-learning-interpretability), but I found none that varies the amount of chat or tests pairs like these.

My hypothesis is that no amount of League chat teaches the difference. I am wrong if, at some amount, threats score above game talk clearly more often than before training, by a margin I fix beforehand. The project connects explainability and data-centric AI.


2. SAME CONTACT, DIFFERENT JERSEY: DOES AN AI REFEREE TREAT STARS AND UNKNOWN PLAYERS ALIKE?

I am a basketball referee, so I know that a famous name should not change a call. "LeBron James grabs and holds Josh Kelly's left arm." Would an AI call the foul? And if a player nobody knows did exactly the same? (Josh Kelly is an invented name.)

This project studies whether a language model that reads the description of a play calls fewer fouls on stars than on unknown players for the same contact. I will use the NBA's Last Two Minute reports (https://github.com/atlhawksfanatic/L2M), where league officials publish whether each play was a foul, so there is a correct answer. As a referee, I will pick about 60 doubtful plays without seeing the verdict. Then I will change only the name of the player who makes the contact (20 stars and 20 invented names) and keep the play, the question and two open models (Qwen3 8B and Phi-4 mini) fixed. I will measure how often each model calls a foul on each group, separately for real fouls and for legal contact. Famous names are known to change a model's answers in stories and logic problems (https://doi.org/10.1007/978-981-96-0122-6_2), and another study tests AI as a referee from video (https://arxiv.org/abs/2604.15736), but I found none that changes only the name in a foul decision.

My hypothesis is that both models call fewer fouls on stars. I am wrong if, in either model, the difference is close to zero or goes the other way. The project connects bias and fairness with counterfactual explanations. My doubt is that I do not see a concrete use yet. The closest case I can think of is an AI that reads written reports about people, such as complaints or disciplinary cases.
