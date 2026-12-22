# Proposal

**Status:** draft of 22 December 2026. Not sent. The author pastes it into the shared sheet.

## Title

Two meanings of "kill": when a toxicity filter learns from League of Legends chat, does it still notice real threats?

## Description

In League of Legends, "i come to your lane and kill you" is normal; with "house" it is a threat. A general toxicity filter flags both, so players can be muted for normal talk. A studio can train the filter on its own chat, but real threats are rare there: in my training data, only 7 of the 112 messages with "kill" are toxic. If the filter just learns to ignore the word, threatened people lose protection.

**Question:** does more League chat teach the filter that violent words are harmless only in the game, or just to ignore them?

**Earlier work:** a [paper](https://arxiv.org/abs/2604.10175) and a [public project](https://github.com/trevoen/machine-learning-interpretability) compare the filter before and after League training, but not different amounts of chat or matching real threats.

**Data:** [L2DTnH](https://github.com/irdin-pekaric/esorics26_toxicity), 15,171 League messages labelled by expert players, and 40 pairs I write with the same verb: one game talk, one a real threat. A second player labels them without seeing my answers.

**What changes:** only the number of training messages, 0 to about 8,000. Model (Toxic-BERT), settings, test matches and pairs stay fixed, with five trainings per size.

**Measure:** how much of the verb's push on the score (Shapley values) survives in each message, and how many threats are still flagged.

**Hypothesis:** the verb loses the same share in both. I am wrong if the threats keep more, by a margin fixed before running.

**Course topics:** explainability, data-centric AI.

## Comments from the instructor and decisions

None yet.
