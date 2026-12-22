"""Pilot: with more League chat, does "kill" get two meanings, or only a lower volume?

Trains the general filter with N League messages. The smaller sets are inside the larger ones, and
everything else is the same for every N: the matches, the settings, the highest number of steps and
the rule for stopping (validation loss, checked every 64 steps). It then measures the violent verb's
Shapley value in the 20 practice groups, in the game and in real life.

Usage: uv run python pilot/chat/amount.py train N SEED [THREADS]
       uv run python pilot/chat/amount.py report
"train" writes results/pilot/chat/amount_<N>_<SEED>.json and verb_own_amount_<N>_<SEED>.csv, and
deletes the trained filter afterwards. "report" writes results/pilot/chat/amount.json.
The practice sentences were written by the AI assistant, so this is a rehearsal and not evidence.
"""
import json
import shutil
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score
from transformers import AutoConfig, AutoModelForSequenceClassification, BertTokenizerFast, get_scheduler

import quieter_or_wiser as qw
from analyse import OUT, ROOT, read
from retrain import BASE, BATCH, data

MAX_STEPS, CHECK, PATIENCE = 500, 64, 2


def batches(n, rng):
    """Endless batches. Each message is used once before any message is used again."""
    while True:
        order = rng.permutation(n)
        yield from (order[i:i + BATCH] for i in range(0, n, BATCH))


def train(n, seed):
    torch.manual_seed(seed)
    rng, start = np.random.default_rng(seed), time.time()
    tok = BertTokenizerFast.from_pretrained(BASE)
    config = AutoConfig.from_pretrained(BASE, num_labels=2, problem_type="single_label_classification")
    model = AutoModelForSequenceClassification.from_pretrained(BASE, config=config, ignore_mismatched_sizes=True)
    fit, val, test = data("current")
    fit = fit.iloc[rng.permutation(len(fit))[:n]]
    texts, y = fit["text"].tolist(), torch.tensor(fit["y"].to_numpy())
    encode = lambda t: tok(list(t), padding=True, truncation=True, max_length=192, return_tensors="pt")

    @torch.no_grad()
    def logits(t):
        model.eval()
        order, out = np.argsort([len(x) for x in t]), torch.empty(len(t), 2)
        for i in range(0, len(t), 128):
            j = order[i:i + 128]
            out[j] = model(**encode([t[k] for k in j])).logits
        return out

    weight, truth = torch.tensor([1.15, 1.0]), torch.tensor(val["y"].to_numpy())
    opt = torch.optim.AdamW(model.parameters(), lr=2e-5)
    sched = get_scheduler("linear", optimizer=opt, num_warmup_steps=0, num_training_steps=MAX_STEPS)
    name = f"own/amount_{n}_{seed}"
    folder, best, wait, kept = ROOT / "models" / name, np.inf, 0, 0
    for step, j in enumerate(batches(len(texts), rng), 1):
        model.train()
        F.cross_entropy(model(**encode([texts[k] for k in j])).logits, y[torch.tensor(j)], weight=weight).backward()
        opt.step(), sched.step(), opt.zero_grad()
        if step % CHECK == 0 or step == MAX_STEPS:
            loss = float(F.cross_entropy(logits(val["text"].tolist()), truth, weight=weight))
            print(f"{n} messages, step {step}, validation loss {loss:.4f}, {time.time() - start:.0f}s", flush=True)
            if loss < best:
                best, wait, kept = loss, 0, step
                folder.mkdir(parents=True, exist_ok=True)
                model.half().save_pretrained(folder)
                model.float()
                tok.save_pretrained(folder)
            else:
                wait += 1
            if wait >= PATIENCE or step == MAX_STEPS:
                break
    model = AutoModelForSequenceClassification.from_pretrained(folder, dtype=torch.float32)
    z = logits(test["text"].tolist())
    p = read(ROOT / "pilot/chat/pairs_practice.csv")
    s = logits(p["text"].tolist())
    s = (s[:, 1] - s[:, 0]).numpy()
    qw.explain(name)
    res = {"messages": len(texts), "toxic": int(y.sum()), "seed": seed, "steps_kept": kept, "steps_run": step, "minutes": round((time.time() - start) / 60, 1),
           "auc_insults_real_messages": round(float(roc_auc_score(test["y"], (z[:, 1] - z[:, 0]).numpy())), 3), "auc_threats_practice": round(float(roc_auc_score(p["meaning"] == "real", s)), 3)}
    (OUT / f"amount_{n}_{seed}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    shutil.rmtree(folder)  # made above, and too large to keep one per run
    print(json.dumps(res), flush=True)


def report():
    value = lambda name: read(qw.path(name)).astype({"verb": float}).groupby("meaning")["verb"].mean()
    before, rows = value("base"), []
    for f in sorted(OUT.glob("amount_*_*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        kept = value(f"own/{f.stem}") / before
        rows.append({**r, "verb_kept_game": round(float(kept["game"]), 3), "verb_kept_real": round(float(kept["real"]), 3)})
    rows.sort(key=lambda r: (r["messages"], r["seed"]))
    (OUT / "amount.json").write_text(json.dumps({"verb_value_before": {k: round(float(v), 2) for k, v in before.items()}, "runs": rows}, indent=1), encoding="utf-8")
    for r in rows:
        print(r)


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report()
    else:
        torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else 4)
        train(int(sys.argv[2]), int(sys.argv[3]))
