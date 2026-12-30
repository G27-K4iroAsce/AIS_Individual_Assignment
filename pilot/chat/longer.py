"""The training of the main study, three times longer, and the best moment is kept. Added after the results.

The rules are in docs/experiment-plan.md ("Extra comparison: our own training, but longer"), written before the first training.
Everything is like amount.py (the original output "toxic", the same messages for each size and seed, the same steps for every
size, a warm-up of 10%), except two things: 384 steps and not 128, and the filter that is kept is the one with the lowest
validation loss after 16, 32, 64, 128, 256 or 384 steps. The test is read once, after the training ends.

Usage: uv run python pilot/chat/longer.py train N SEED     (skips a training that is already done)
       uv run python pilot/chat/amount_queue.py longer 0,1,2,3,4     (all the trainings, one at a time)
       uv run python pilot/chat/longer.py score study      (reads the pairs with the trained filters)
       uv run python pilot/chat/longer.py report study
Writes the same files as recipe.py, in models/own/longer/, results/study/longer/ and results/study/longer.json.
"""
import copy
import json
import math
import sys
import time

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score
from transformers import AutoModelForSequenceClassification, BertTokenizerFast, get_scheduler

import amount as a
import recipe as r
from retrain import BASE, BATCH, data

STEPS, WARM_UP, LOOKS = 3 * a.STEPS, 3 * a.WARM_UP, (16, 32, 64, 128, 256, 384)  # 384 steps, 39 of warm-up
r.MODELS, r.FOLDER = a.ROOT / "models/own/longer", a.ROOT / "results/study/longer"  # recipe.py scores and reports from here


def made_with():
    m = a.made_with()
    m["code_sha256"]["longer.py"] = a.hashlib.sha256(a.Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    m["settings"] |= {"steps": STEPS, "warm_up_steps": WARM_UP, "output": "the original, toxic", "kept": f"lowest validation loss, measured after {LOOKS} steps"}
    return m


def train(n, seed):
    out = r.FOLDER / f"{n}_{seed}.json"
    if out.exists():
        return print(out.name, "is already done")
    start, began, recipe = time.time(), time.strftime("%Y-%m-%d %H:%M"), made_with()
    pick, order = np.random.default_rng([seed, 0]), np.random.default_rng([seed, 1])  # the same as in amount.py
    tok, model = BertTokenizerFast.from_pretrained(BASE), AutoModelForSequenceClassification.from_pretrained(BASE)
    fit, val, test = data("current")
    fit = a.subset(fit, n, pick)
    texts, y, ids = fit["text"].tolist(), torch.tensor(fit["y"].to_numpy()), fit["id"].astype(str).to_numpy()
    encode = lambda t: tok(list(t), padding=True, truncation=True, max_length=192, return_tensors="pt")

    @torch.no_grad()
    def read(messages):
        """Log-odds of toxic."""
        model.eval()
        by_length, z = np.argsort([len(t) for t in messages]), np.empty(len(messages))
        for i in range(0, len(messages), 128):
            j = by_length[i:i + 128]
            z[j] = model(**encode([messages[k] for k in j])).logits[:, 0].numpy()
        return z

    opt = torch.optim.AdamW(model.parameters(), lr=a.RATE)
    sched = get_scheduler("linear", optimizer=opt, num_warmup_steps=WARM_UP, num_training_steps=STEPS + 1)
    opt.step(), sched.step()  # the schedule starts at zero, so this skips a first step that would change nothing
    torch.manual_seed(seed)
    steps, looks, best, kept, truth = [], [], math.inf, None, torch.tensor(val["y"].to_numpy())
    for step, j in zip(range(1, STEPS + 1), a.batches(len(texts), order)):
        model.train()
        loss = a.loss_of(model(**encode([texts[k] for k in j])).logits[:, 0], y[torch.tensor(j)])
        loss.backward()
        steps.append({"step": step, "learning_rate": opt.param_groups[0]["lr"], "error": round(loss.item(), 5), "toxic_in_batch": int(y[torch.tensor(j)].sum()), "message_ids": " ".join(ids[j])})
        opt.step(), sched.step(), opt.zero_grad()
        if step in LOOKS:
            z = read(val["text"].tolist())
            error = float(a.loss_of(torch.tensor(z), truth))
            looks.append({"step": step, "validation_loss": round(error, 4), "validation_auc": round(float(roc_auc_score(truth, z)), 3)})
            print(n, seed, looks[-1], f"{time.time() - start:.0f}s", flush=True)
            if error < best:
                best, kept, kept_step = error, copy.deepcopy(model.state_dict()), step
    model.load_state_dict(kept)
    scores = pd.concat([pd.DataFrame({"part": k, "row": range(len(d)), r.LAST: read(d["text"].tolist())}) for k, d in (("validation", val), ("test", test))], ignore_index=True)
    r.FOLDER.mkdir(parents=True, exist_ok=True)
    scores.round(4).to_csv(out.with_suffix(".csv"), index=False)
    pd.DataFrame(steps).to_csv(r.FOLDER / f"{n}_{seed}_steps.csv", index=False)
    model.half().save_pretrained(r.MODELS / f"{n}_{seed}")
    tok.save_pretrained(r.MODELS / f"{n}_{seed}")
    res = {"messages": n, "seed": seed, "toxic": int(y.sum()), "began": began, "minutes": round((time.time() - start) / 60, 1), "kept_epoch": round(kept_step * BATCH / n, 1), "steps_of_the_kept_filter": kept_step,
           "steps_done": STEPS, "looks": looks, "made_with": recipe, "trained_filter_sha256": a.sha(r.MODELS / f"{n}_{seed}/model.safetensors")}
    part = out.with_suffix(".tmp")  # in one move, so that a stop in the middle cannot leave half a file
    part.write_text(json.dumps(res, indent=1), encoding="utf-8")
    part.replace(out)


if __name__ == "__main__":
    torch.set_num_threads(5)
    if sys.argv[1] == "train":
        train(int(sys.argv[2]), int(sys.argv[3]))
    else:
        {"score": r.score, "report": r.report}[sys.argv[1]]()
