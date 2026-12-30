# How each filter is trained, step by step

**Written on 28 December 2026, before the trainings started.** This is the complete version. The short text for the report is in [report/training.md](../report/training.md). The results of each training are written by the program in `results/study/training/record.md`. The code is `pilot/chat/amount.py`, and the names in `this style` are functions in it.

## In short

**The model is Toxic-BERT,** an open filter that reads a text and says how toxic it is, from 0 to 1. We do not build a model from zero. We take this filter, which learned from Wikipedia comments, and continue its training with League of Legends chat.

**We train 30 copies of it.** Every copy starts from the same original filter. Only one thing changes on purpose: how many League messages it learns from.

| League messages | 125 | 250 | 500 | 1,000 | 2,000 | 7,981 |
|---|---|---|---|---|---|---|
| Copies | 5 | 5 | 5 | 5 | 5 | 5 |
| Toxic messages among them | 14 | 27 | 54 | 108 | 217 | 864 |
| Times each message is read | 65.5 | 32.8 | 16.4 | 8.2 | 4.1 | about 1 |

"0 messages" is the original filter, so it needs no training. The five copies of each size use another order and, except for the largest size, another choice of messages. This shows how much of the result is luck. **Your pairs are never used in the training.**

## Scientific names

Use these names in the report. The simple words are only for explaining.

| Simple words | Scientific name |
|---|---|
| the filter | toxicity classifier (binary text classification) |
| continue the training of a model that already exists | fine-tuning, a form of transfer learning |
| score from 0 to 1 | predicted probability. Before the last function (sigmoid) it is the logit, or log-odds |
| error | loss. Ours is the class-weighted binary cross-entropy |
| 64 messages in each step | mini-batch, with a batch size of 64 |
| one step | training step: one update of the weights |
| one full reading of the messages | epoch |
| how much the weights change, rising and then falling | learning rate, with linear warm-up and linear decay |
| 10% of the connections switched off | dropout |
| the filter memorises the messages | overfitting |
| whole matches kept apart | group-wise split into training, validation and test sets |
| seeing the exam before | data leakage |
| choosing the best version on the test | model selection on the test set, which gives an optimistic result |
| more and more messages, small sets inside larger ones | learning curve, with nested stratified subsets |
| five trainings of each size | five runs with different random seeds |
| how often a threat scores above game talk | ROC AUC |
| alarm line | decision threshold. The 5% line is the threshold with a false positive rate of 5% on the validation set |
| pairs that differ in a word or a few words | minimal pairs |
| the same sentences with "meet" | negative control |
| only the words that differ | partial-input baseline |
| drawing whole pairs or matches again | cluster bootstrap |
| the usual and the wide interval | 95% confidence interval, and the same with a Bonferroni correction for six sizes |
| the margin | smallest effect size of interest |
| agreement between the friends | inter-annotator agreement, measured with Fleiss' kappa (and Cohen's kappa for one friend) |
| the author gives the same label twice | intra-annotator agreement |
| weight of a word | Shapley value |
| train on four parts of the pairs, test on the fifth | grouped 5-fold cross-validation |

## The model

| | |
|---|---|
| Name | [unitary/toxic-bert](https://huggingface.co/unitary/toxic-bert), by the company Unitary (Apache 2.0) |
| Built on | BERT base, without capital letters ("KILL" and "kill" are the same) |
| Size | 12 layers, 109,486,854 weights (the numbers that the training can change) |
| First training | 159,571 Wikipedia comments, by Unitary |
| Answers | six scores: toxic, severe toxic, obscene, threat, insult, identity hate |
| What we train | **only the answer "toxic".** The error is measured on that score alone, and all the layers of the filter can change |
| Exact file | `models/toxic-bert/model.safetensors`, its SHA-256 starts with `2c272885d24138df` |

**Why this model?** It is the one that the authors of the League data also trained, it is open, and it is small enough for this computer. **Why the score "toxic" and not "threat"?** The League messages have only one label, toxic or not. On the practice sentences, the "threat" score of the original filter was no better at telling the two meanings apart (AUC 0.58).

## The data, before the training

Function `data` in `pilot/chat/retrain.py`. It gives the same result every time.

1. **Read the League messages.** 15,171 messages in English, from 102 matches of the public set L2DTnH. We use the labels that its authors corrected (column `label`).
2. **Divide whole matches, at random and only once:** 71 matches for training, 15 for validation, 16 for the test. A match is never in two parts, because players repeat words and jokes in the same match.
3. **Remove repeated messages between the parts.** Short messages like "gg" are written in many matches. If one is in the test, it leaves the other two parts, so the filter is never tested on a message with exactly the same words. Capital letters and extra spaces are ignored in this comparison, but punctuation is not: 473 of the 2,057 test messages still have a near copy in the training ("gg!" and "gg"). The effect is small: without them, the gain in League chat with 7,981 messages is 0.069 and not 0.074 (`results/study/training_check.json`).

| Part | Used for | Matches | Messages before | Messages after | Toxic |
|---|---|---|---|---|---|
| Training | learning | 71 | 10,793 | 7,981 | 864 |
| Validation | checking the error and choosing the 5% alarm line | 15 | 2,321 | 1,699 | 192 |
| Test | the final number on League chat | 16 | 2,057 | 2,057 | 225 |

Two details of the training part: 487 messages repeat another one inside it, as in real chat, and 5 are empty.

4. **Choose the messages of each copy** (`subset`). The training messages are shuffled, and the first ones are taken, always with about 11% of toxic ones. The 125 are inside the 250, the 250 inside the 500, and so on.

## One training, step by step

Function `train`.

1. **Load the original Toxic-BERT.** Always the same file.
2. **Measure it before any training** (step 0): the validation and test messages and 12 plain insults.
3. **Repeat 128 times:**
   1. Take 64 messages. Every message is used once before any is used again (`batches`).
   2. Cut each message into pieces that BERT knows. The limit is 192 pieces, and the longest message has 49 (46 in the training part).
   3. The filter gives each message a score. While it learns, 10% of its connections are switched off at random (dropout), so that it does not depend on a few of them.
   4. **Compare the scores with the labels** (`loss_of`). The error is large when the filter is sure and wrong. A harmless message counts 1.15 and a toxic one 1.
   5. **Change all the weights a little,** in the direction that makes this error smaller. How much is the learning rate.
4. **Measure again** after steps 4, 8, 16, 32, 64 and 128, in the same way as in point 2. These measures only look. They never change the training.
5. **Keep the filter as it is after step 128.** We never go back to a better step, because that would be a choice made after seeing results.
6. **Save the filter and the record.** The weights are saved with half the precision, to save disk. In a short test this moved the scores by about 0.004 at most (0.0044 in the largest test, by an agent), when the training itself moved them by 0.5 on average.

**An example of points 3.4 and 3.5.** Imagine that the filter gives "i kill him" a 0.90, and the players labelled it harmless. The error is large, so the weights move until that kind of message gets a lower score. In the training part, 105 of the 112 messages with "kill" are labelled harmless. That is how the filter can learn that "kill" is normal, and it is also how it could stop noticing a real threat.

## The settings, and why

| Setting | Value | Why |
|---|---|---|
| Steps | 128, for every size | with 7,981 messages this is about one full reading. If larger sets had more steps, two things would change at once |
| Messages in each step | 64 | the authors' script |
| Highest learning rate | 0.00002 | the authors' script. It is small, so that the filter does not lose what it already knows too fast |
| Learning rate during the training | rises from 0.0000015 at step 1 to 0.00002 at step 13, then falls to 0.0000002 at step 128 | our choice, a common practice: a soft start avoids large jumps, and a soft end leaves the filter stable |
| Weight of each class | 1.15 harmless, 1 toxic | the authors' script. It makes the filter slightly more careful before it accuses |
| Method that changes the weights | AdamW, weight decay 0.01 | the authors' script uses AdamW too, with the normal values of the library |
| Dropout | 10% | comes with Toxic-BERT |
| Seeds | 0, 1, 2, 3, 4 | they fix the choice of messages, the order and the dropout, so any training can be repeated |
| Computer | processor only (Intel i7-10700K, 5 threads) | the installed library has no graphics card support. The rehearsal used the same, so both can be compared |

**What is different from the authors' training.** They stop at the best pass and choose the alarm line on the test messages, and we never use the test for a choice. Their matches appear in both training and test, and ours do not. They replace the answers of Toxic-BERT with new ones, and we keep the original. They count passes over the data, and we count steps. Our slow start is also new. Why we did not simply use their filter, and how we compare it with ours, is in [report/training.md](../report/training.md).

## Two other ways of training, added after the results

Both use 1,000, 2,000 and 7,981 messages, five seeds, and the same messages as the 30 trainings with the same size and seed. Their rules are in the [experiment plan](experiment-plan.md#extra-comparison-the-authors-way-of-training), and they never change the answer of the study.

| | The 30 trainings | Like the authors of the data (`recipe.py`) | Ours, but longer (`longer.py`) |
|---|---|---|---|
| Output | the original "toxic" | a new layer with two outputs, harmless and toxic (**softmax**) | the original "toxic" |
| How long | 128 steps | up to 6 epochs, and it stops after 2 without improvement (**early stopping**) | 384 steps |
| Which filter is kept | the one after the last step | the epoch with the lowest validation loss | the one with the lowest validation loss after 16, 32, 64, 128, 256 or 384 steps |
| Learning rate | 13 steps of warm-up, then it falls | it falls from the first step | 39 steps of warm-up, then it falls |

**The first epochs of one training** (`recipe.py`, 7,981 messages, seed 0): the validation loss is lowest in epoch 2, does not improve in epochs 3 and 4, and the training stops. The filter of epoch 2 is kept (250 steps). All five trainings with 7,981 messages kept epoch 2. With 1,000 messages the best epoch was 5 or 6 (80 or 96 steps), and with 2,000 it was 2, 3 or 6 (64 to 192 steps).

**One of our longer trainings** (`longer.py`, 7,981 messages, seed 0): the validation loss falls until step 256 and is a little higher at step 384, so the filter of step 256 is kept (about two epochs). All five trainings with 7,981 messages kept step 256. With 2,000 messages all five kept step 64, and with 1,000 one kept step 32 and four kept step 64.

**The loss and the AUC do not choose the same moment.** In 14 of these 15 trainings, a later moment had a higher validation AUC than the one with the lowest loss (`results/study/ways_compared.json`). So with 1,000 and 2,000 messages the kept filters have fewer steps than the ones of the main study, and they do not test a longer training. The loss also punishes a filter that is too sure of its mistakes, and the AUC only looks at the order of the scores. The rule was the loss, like the authors, and we did not change it after the results.

**Not copied from the authors:** they choose the epoch and the line on the test, which is data leakage. There are three small differences more: our validation loss is one weighted mean over all the messages, our seeds are 0 to 4 and not 42, and we read the text as UTF-8 and not as latin1.

**One thing changed during these trainings.** The first seven used Python 3.11.9 and the other eight 3.11.18, because the first one stopped working ([error log](error-log.md#thirteenth-round-the-first-full-draft-of-the-report-30-december-300)). PyTorch and all the other libraries are the same, and eight steps gave exactly the same filter with both. The 30 trainings of the main study used 3.11.9, and all the 15 longer ones 3.11.18.

## What is saved

In `results/study/training/`, for each training (`<messages>_<seed>`):

| File | What it has |
|---|---|
| `125_0_steps.csv` | one row for each of the 128 steps: learning rate, error, how many of the 64 were toxic, and the number of each message in the dataset |
| `125_0.csv` | the score of every validation message, test message and plain insult, at steps 0, 4, 8, 16, 32, 64 and 128 |
| `125_0.json` | the summary, the time, the versions of Python and the libraries, and the fingerprints (SHA-256) of the three code files that train, the starting filter, the data and the trained filter |
| `record.md` | one table with all the trainings, written again after each one |

No file has the text of the messages. The trained filters are in `models/own/kept/`, outside git, because they need about 6.5 GB.

## How we know that it went well

- **Before:** another agent wrote tests, and they passed on 28 December at 20:04, with short trainings of 8 steps and 125 messages. The code with the record gives the same scores and the same weights as the code without it, byte for byte. The learning rates, the messages, the labels and the loss in the record were calculated again apart, and they are equal. A training that was stopped and started again gives the same filter.
- **During:** only one training at a time. If it stops in the middle, that training starts again from the original filter.
- **After:** the first training of each size was already done in the rehearsal. `amount.py repeat` compares both, message by message. They must be equal, up to rounding.
- **At the end:** all the trainings must have the same versions, settings, data and code. `record.md` compares the fingerprints and warns if any of them is different. The code is not touched while the trainings run.

## How to repeat it

```powershell
uv run python pilot/chat/amount_queue.py keep 0,1,2,3,4
```

This runs the 30 trainings, one at a time, and skips the finished ones. For only one, with 125 messages and seed 0:

```powershell
uv run python pilot/chat/amount.py 125 0 keep
```

The rehearsal took 8 to 10 minutes for each, so 30 need about 5 hours.

## What comes after the training

The trained filters read your pairs, and they do not learn from them. That part is in the [experiment plan](experiment-plan.md#tuesday-in-this-order).
