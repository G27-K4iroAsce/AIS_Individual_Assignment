"""Pilot: train the League filter again, without the leaks of the published one.

The published filter chose its best epoch and its threshold on the test messages,
and every match appears in both training and test. Here whole matches are kept
apart (70% training, 15% validation, 15% test), messages repeated between the
parts are removed from training, and only the validation part guides decisions.
Other settings follow the authors' script (learning rate 2e-5, batch 64, class
weights 1.15 and 1.0, best validation loss).

Usage: uv run python pilot/chat/retrain.py current|old SEED
  "current" uses the corrected labels and "old" the labels before the correction.
Writes models/own/<labels>_<seed>/ and results/pilot/chat/own_<labels>_<seed>.csv.
"""
import sys
import time

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from transformers import AutoConfig, AutoModelForSequenceClassification, BertTokenizerFast, get_scheduler

from analyse import OUT, RAW, ROOT, norm, read

BASE = ROOT / "models/toxic-bert"
MAX_EPOCHS, PATIENCE, BATCH = 4, 1, 64


def data(labels):
    d = pd.concat([read(RAW / f"2_16000_chatlogs_english_only_{s}_split.csv", sep=None, engine="python", encoding="utf-8-sig") for s in ("train", "test")], ignore_index=True)
    d["y"] = d["label" if labels == "current" else "old_label"].astype(float).astype(int)
    d["text"], d["key"] = d["message"].astype(str), d["message"].map(norm)
    # The split never changes with the seed, so every run is judged on the same matches.
    fit, rest = next(GroupShuffleSplit(1, test_size=0.30, random_state=0).split(d, groups=d["chatlog_id"]))
    rest = d.iloc[rest]
    a, b = next(GroupShuffleSplit(1, test_size=0.50, random_state=0).split(rest, groups=rest["chatlog_id"]))
    val, test, fit = rest.iloc[a], rest.iloc[b], d.iloc[fit]
    val = val[~val["key"].isin(set(test["key"]))]
    fit = fit[~fit["key"].isin(set(test["key"]) | set(val["key"]))]
    return fit, val, test


def main(labels, seed):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    tok = BertTokenizerFast.from_pretrained(BASE)
    config = AutoConfig.from_pretrained(BASE, num_labels=2, problem_type="single_label_classification")
    model = AutoModelForSequenceClassification.from_pretrained(BASE, config=config, ignore_mismatched_sizes=True)
    fit, val, test = data(labels)
    print(labels, seed, "messages", len(fit), len(val), len(test), "toxic", int(fit.y.sum()), int(val.y.sum()), int(test.y.sum()), flush=True)
    encode = lambda t: tok(list(t), padding=True, truncation=True, max_length=192, return_tensors="pt")

    @torch.no_grad()
    def logits(texts):
        model.eval()
        order, out = np.argsort([len(t) for t in texts]), torch.empty(len(texts), 2)
        for i in range(0, len(texts), 128):
            j = order[i:i + 128]
            out[j] = model(**encode([texts[k] for k in j])).logits
        return out

    weight = torch.tensor([1.15, 1.0])
    opt = torch.optim.AdamW(model.parameters(), lr=2e-5)
    steps = MAX_EPOCHS * int(np.ceil(len(fit) / BATCH))
    sched = get_scheduler("linear", optimizer=opt, num_warmup_steps=0, num_training_steps=steps)
    texts, y = fit["text"].tolist(), torch.tensor(fit["y"].to_numpy())
    best, wait, folder = np.inf, 0, ROOT / f"models/own/{labels}_{seed}"
    for epoch in range(MAX_EPOCHS):
        model.train()
        start, order = time.time(), rng.permutation(len(texts))
        # Batches of similar length, in random order: the same data with less padding.
        pools = [sorted(order[i:i + BATCH * 20], key=lambda k: len(texts[k])) for i in range(0, len(order), BATCH * 20)]
        batches = [p[i:i + BATCH] for p in pools for i in range(0, len(p), BATCH)]
        for b in rng.permutation(len(batches)):
            j = batches[b]
            F.cross_entropy(model(**encode([texts[k] for k in j])).logits, y[torch.tensor(j)], weight=weight).backward()
            opt.step(), sched.step(), opt.zero_grad()
        z = logits(val["text"].tolist())
        loss = float(F.cross_entropy(z, torch.tensor(val["y"].to_numpy()), weight=weight))
        print(f"epoch {epoch + 1} validation loss {loss:.4f} AUC {roc_auc_score(val.y, (z[:, 1] - z[:, 0]).numpy()):.3f} in {time.time() - start:.0f}s", flush=True)
        if loss < best:
            best, wait = loss, 0
            folder.mkdir(parents=True, exist_ok=True)
            model.half().save_pretrained(folder)  # half size on disk
            model.float()
            tok.save_pretrained(folder)
        else:
            wait += 1
            if wait > PATIENCE:
                break
    model = AutoModelForSequenceClassification.from_pretrained(folder, dtype=torch.float32)
    parts = []
    for name, part in (("validation", val), ("test", test)):
        z = logits(part["text"].tolist())
        parts.append(part[["id", "message", "label", "old_label", "chatlog_id"]].assign(part=name, logit=(z[:, 1] - z[:, 0]).numpy()))
    out = pd.concat(parts)
    out.to_csv(OUT / f"own_{labels}_{seed}.csv", index=False)
    t = out[out["part"] == "test"]
    print("test AUC, current labels", round(roc_auc_score(t["label"].astype(int), t["logit"]), 3), "old labels", round(roc_auc_score(t["old_label"].astype(float).astype(int), t["logit"]), 3), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
