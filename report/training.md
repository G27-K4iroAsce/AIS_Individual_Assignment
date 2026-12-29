# How the League filter is trained

**Status:** draft of 28 December 2026. Part 1 is a draft for the method section, to be put in your own words. Part 2 is for you, to prepare the discussion. Every step and setting, with its reason, is in [docs/training-steps.md](../docs/training-steps.md). Numbers: `results/pilot/chat/training_facts.json`, made by `pilot/chat/training_facts.py`.

## Part 1: text for the report

The filter learns twice: first from Wikipedia, then from League of Legends.

**First training: Wikipedia.** Toxic-BERT [1] was trained by the company Unitary, not by us. It starts from BERT [5], a general language model, and learned from 159,571 comments written on Wikipedia discussion pages and labelled by people [2]. It gives each text six scores: toxic, severe toxic, obscene, threat, insult and identity hate. Threats were rare in that training. Only 478 comments have the label "threat" (0.3%), against 7,877 with the label "insult". So the filter arrives with some knowledge of threats, but not much.

**Second training: League chat.** We fine-tune this classifier on L2DTnH [3], a public set of about 16,000 chat messages from League matches. Experienced players labelled them. All eight labelled the first 5,000, where a message counts as toxic if at least two of them said so, and three labelled the rest. We use the English messages and a group-wise split, where a whole match is in only one set: 71 matches for training (7,981 messages, 864 toxic), 15 for validation (1,699) and 16 for the test (2,057). Messages repeated between the parts are used in only one of them.

In each training step the filter reads a mini-batch of 64 messages and predicts how toxic each one is. The optimiser (AdamW) then updates the weights to reduce the loss, a class-weighted binary cross-entropy. We train only the output "toxic". Every filter gets the same 128 steps, and only the number of different messages changes: 125, 250, 500, 1,000, 2,000 or 7,981. This makes the comparison fair, but it has a cost. With 125 messages the training has about 65 epochs, and with 7,981 about one. The sets are nested and stratified: smaller sets are inside the larger ones, always with about 11% of toxic messages. Each size is trained with five random seeds, which change the order and, except for the largest, the messages.

The learning rate, which says how big each update is, has a linear warm-up of 13 steps to 0.00002 and then a linear decay to almost zero. This value, the batch of 64 and the weights of the two classes (1.15 for harmless, 1 for toxic) come from the script of the authors of L2DTnH [4]. We made four important changes. Their script selects the best epoch and the decision threshold on the test set, and we never use the test set for a choice. Their matches appear in both training and test, and ours do not. They replace the output of Toxic-BERT with a new one, and we keep the original, so that 0 messages is a true starting point. They train by epochs, and we train every size for the same 128 steps.

**Why we trained our own filters.** The authors of L2DTnH also published a filter trained on this chat. It could not answer our question, for three reasons.

1. *It has one amount of chat.* It learned from 12,136 messages. We need filters that learned from different amounts.
2. *Its published result is not an independent test.* The split was made at random, message by message, which allows data leakage: all 102 matches are in both the training and the test set, and 964 of the 3,035 test messages have a text that is also in the training set. The script also does the model selection on the test set, for the best epoch and for the decision threshold [4].
3. *It has another output.* Toxic-BERT's six scores were replaced by a new one, so the original filter is not its exact starting point.

The authors also describe a second version, divided by match, to test groups of messages [3]. We did not find that version in their repository. The paper says that its results for single messages agree with those of the first version, with small differences in the recall. In the tables, the four numbers are the same for both (Tables 3 and 4), so we cannot see how large that difference is.

We still measure the published filter and report it next to ours, as a comparison. No filter was trained on our pairs, so there the published one has no advantage of that kind. On League chat it does: 1,793 of our 2,057 test messages (87%) were in its training, as the same message or the same text. So for League chat we compare the filters on the other 264. Even there it keeps two small advantages: it learned from other messages of the same matches, and its best version was chosen with a test that includes these 264. It is also one filter, trained for longer and with another output, against five of ours, so a difference does not have a single cause.

**What the League messages teach.** They are short: half of them have three words or fewer. "Kill" and its forms appear in 112 training messages, and only 7 of those are labelled toxic. "Feed" and its forms appear in 162, and 73 are toxic. "irl" or "real life" appears in one. So with all the messages the filter is told more than 100 times that "kill" is harmless, and that "feed" can be an insult. With 125 messages, only 1 to 3 have "kill". No size has more than one message that mentions real life.

## Part 2: how this helps the discussion

The rows are possible explanations, not results. When the numbers arrive, keep the ones that fit and drop the others.

| What happens in the training | What it could cause | Where we would see it | What a studio could do |
|---|---|---|---|
| "Kill" is harmless in 105 of 112 messages, when all are used | the filter turns the word down everywhere, also in real threats | the verb loses the same share in both sides of a pair | add real threats to the League messages, for example the 478 from Wikipedia |
| Almost no message is about real life | it cannot learn that "lane" and "house" change the meaning | the main number stays near the starting point | write or collect examples of threats, and ask players for help |
| Insults and threats share one label, "toxic" | a gain on insults hides a loss on threats | the League number rises while flagged threats fall | a separate label, or a separate filter, for threats |
| Harmless messages weigh more (1.15 against 1) and are nine in ten | all scores go down | fewer alarms at the usual line, for threats too | choose the alarm line again after each training, with threats in the test |
| Small sets are read up to 65 times | the filter memorises them | the validation error rises again | stop earlier, or use more messages |
| Each message is read alone | the threat may be in the message before | mistakes that a player understands from the conversation | give the filter the last messages too |

**Questions for you, for when we have the results**

1. Which of these did you expect? Which one surprised you?
2. If you worked at Riot, which one would you do on Monday, and what would it cost the players?
3. Is it acceptable to release a filter that is better at insults and worse at threats?
4. How would you notice the problem if you only looked at the usual test, the toxic League messages?

## References used here

| | Reference | Page opened |
|---|---|---|
| 1 | Hanu, L., Thewlis, J., and Unitary team (2020). *Detoxify*. [Code](https://github.com/unitaryai/detoxify), [model](https://huggingface.co/unitary/toxic-bert) | 28 Dec |
| 2 | Jigsaw, *Toxic Comment Classification Challenge* (2018). [Public copy](https://huggingface.co/datasets/thesofakillers/jigsaw-toxic-comment-classification-challenge), where the comments were counted | 28 Dec |
| 3 | Ave, J., Pekaric, I., Frohner, M., and Apruzzese, G. (2026). *"bot lane noob" Towards Deployment of NLP-based Toxicity Detectors in Video Games*. [arXiv:2604.10175](https://arxiv.org/abs/2604.10175), accepted at ESORICS 2026 | 28 Dec |
| 4 | The authors' training script, [`finetune_english_only.py`](https://github.com/irdin-pekaric/esorics26_toxicity) | 28 Dec |
| 5 | Devlin, J., Chang, M.-W., Lee, K., and Toutanova, K. (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*. NAACL-HLT 2019, pages 4171 to 4186. [doi:10.18653/v1/N19-1423](https://aclanthology.org/N19-1423/) | 28 Dec, page only |

**Be fair to the authors when you write this.** Their filter is not a bad one. In the rehearsal, on the 264 messages that are new for both, it was better at League chat than ours (AUC 0.970 against 0.947, `results/pilot/chat/published_league.json`). Three filters of the first pilot, trained like the authors' script but on our messages only (up to 4 passes, the best one chosen on our validation messages), get 0.964 there (`results/study/chair.json`, added after the results). So the way of training seems to matter, and the extra messages seem to add little. We cannot say which part of the training it is: more passes, keeping the best one, the learning rate or the new output. What we can say is that its published result is not an independent test, not that the result is wrong. Their goal was also different: to detect toxic messages during a match. They did not set out to study what the filter does with "kill".

**A detail to know if someone asks.** The paper says four epochs and does not mention class weights. The script has up to six epochs and the weights 1.15 and 1. We followed the script.
