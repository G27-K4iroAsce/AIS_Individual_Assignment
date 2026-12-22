"""Pilot: does more League chat teach the filter to tell real threats from game talk?

Goes on training Toxic-BERT's own "toxic" output with N League messages. Only N changes: every run
has the same number of training steps, the same settings and messages from the same pool of matches. Smaller sets are inside
larger ones, with the same share of toxic messages. Small sets repeat their messages more often, which
cannot be avoided when the steps are equal.

The filter is measured at several steps of the same run, so nothing depends on when to stop. Step 0 is
the original filter, which is also the answer for N = 0. Changed after an audit on 22 December: before,
the runs stopped at different steps, and the number of steps changed together with N.

Usage: uv run python pilot/chat/amount.py N SEED [THREADS]   (skips a run that is already done)
       uv run python pilot/chat/amount.py report
Writes results/pilot/chat/amount/<N>_<SEED>.json and a .csv with the score of every message and
sentence at every step. The trained filter is deleted. "report" writes amount.json.
The practice sentences were written by the AI assistant, so this is a rehearsal and not evidence.
"""
import json
import shutil
import sys
import time

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score
from transformers import AutoModelForSequenceClassification, BertTokenizerFast, get_scheduler

import word_change as wc
from analyse import OUT, ROOT, read
from explain import Filter
from retrain import BASE, BATCH, data

STEPS, WARM_UP = 128, 13
LOOK = (0, 4, 8, 16, 32, 64, 128)
FALSE_ALARMS = 0.05  # share of harmless validation messages above the alarm line
FOLDER = OUT / "amount"
wc.EXACT_UP_TO = 9  # words. The longest sentences have 9, so every Shapley value is exact


def subset(fit, n, rng):
    """n messages with the same share of toxic ones as the whole set. Smaller sets are inside larger ones."""
    fit = fit.iloc[rng.permutation(len(fit))]
    toxic = round(n * fit["y"].mean())
    return pd.concat([fit[fit["y"] == 1].head(toxic), fit[fit["y"] == 0].head(n - toxic)])


def batches(n, rng):
    """Endless batches of one size. Every message is used once before any message is used again."""
    waiting = np.empty(0, dtype=int)
    while True:
        while len(waiting) < BATCH:
            waiting = np.r_[waiting, rng.permutation(n)]
        yield waiting[:BATCH]
        waiting = waiting[BATCH:]


def sentences():
    here = ROOT / "pilot/chat"
    practice, insults = read(here / "pairs_practice.csv"), read(here / "insults_control.csv")
    e = pd.read_csv(ROOT / "data/chat/example_pairs.csv", sep=";", encoding="utf-8-sig")
    examples = pd.concat([e.assign(meaning=m, text=e[m]) for m in ("game", "real")])[["pair", "about", "meaning", "text"]]
    return practice, insults, examples


def push(flt, d):
    """Shapley value of the marked word in each sentence, and of all the other words together."""
    rng = np.random.default_rng(0)
    plans = [wc.plan(t.split(), rng) for t in d["text"]]
    texts = sorted({x for p in plans for x in p[2]})
    score = dict(zip(texts, flt.logit(texts, batch=256)))
    phi = [wc.values(len(t.split()), o, s, score, xs) for (o, s, xs), t in zip(plans, d["text"])]
    at = [t.split().index(w) for t, w in zip(d["text"], d["word"])]
    return np.array([p[k] for p, k in zip(phi, at)]), np.array([p.sum() - p[k] for p, k in zip(phi, at)])


def explain(name):
    flt, (practice, insults, _) = Filter(name), sentences()
    (verb, rest), (insult, _) = push(flt, practice), push(flt, insults)
    real = (practice["meaning"] == "real").to_numpy()
    return {"verb_game": verb[~real].mean(), "verb_real": verb[real].mean(), "rest_game": rest[~real].mean(), "rest_real": rest[real].mean(), "insult": insult.mean()}


def threat_auc(d, z):
    """Chance that a threat scores above game talk, apart for "him" and "you", then averaged."""
    about = d["target"] if "target" in d else d["about"]
    return float(np.mean([roc_auc_score(d.loc[about == a, "meaning"] == "real", z[(about == a).to_numpy()]) for a in ("him", "you")]))


def loss_of(z, y, weight=torch.tensor([1.15, 1.0])):
    """The authors' weights: harmless 1.15, toxic 1."""
    return F.binary_cross_entropy_with_logits(z, y.float(), weight=weight[y], reduction="sum") / weight[y].sum()


def train(n, seed):
    out = FOLDER / f"{n}_{seed}.json"
    if out.exists():
        return print(out.name, "is already done")
    start, FOLDER_MODEL = time.time(), ROOT / f"models/own/amount_{n}_{seed}"
    # Separate random numbers for the messages, the batches and the dropout, so that one does not move the others.
    pick, order = np.random.default_rng([seed, 0]), np.random.default_rng([seed, 1])
    tok, model = BertTokenizerFast.from_pretrained(BASE), AutoModelForSequenceClassification.from_pretrained(BASE)
    fit, val, test = data("current")
    if not 0 < n <= len(fit):
        raise SystemExit(f"choose between 1 and {len(fit)} messages. The answer for 0 is step 0 of any run")
    fit = subset(fit, n, pick)
    texts, y = fit["text"].tolist(), torch.tensor(fit["y"].to_numpy())
    encode = lambda t: tok(list(t), padding=True, truncation=True, max_length=192, return_tensors="pt")
    practice, insults, examples = sentences()
    parts = {"validation": val, "test": test, "practice": practice, "insults": insults, "examples": examples}
    table = pd.concat([pd.DataFrame({"part": k, "row": range(len(d))}) for k, d in parts.items()], ignore_index=True)
    everything = [t for d in parts.values() for t in d["text"]]

    @torch.no_grad()
    def scores():
        """Log-odds of toxic for every message and sentence."""
        model.eval()
        by_length, z = np.argsort([len(t) for t in everything]), np.empty(len(everything))
        for i in range(0, len(everything), 128):
            j = by_length[i:i + 128]
            z[j] = model(**encode([everything[k] for k in j])).logits[:, 0].numpy()
        return z

    looks = []

    def look(step):
        z = table[f"step_{step}"] = scores()
        z = {k: z[(table["part"] == k).to_numpy()] for k in parts}
        z = {k: np.asarray(v) for k, v in z.items()}
        line = float(np.quantile(z["validation"][(val["y"] == 0).to_numpy()], 1 - FALSE_ALARMS))
        r = {"step": step, "validation_loss": round(float(loss_of(torch.tensor(z["validation"]), torch.tensor(val["y"].to_numpy()))), 4),
             "auc_toxic_test_messages": round(float(roc_auc_score(test["y"], z["test"])), 3), "auc_threats": {k: round(threat_auc(d, z[k]), 3) for k, d in (("practice", practice), ("examples", examples))},
             "alarm_line_at_5_percent": round(line, 2), "flagged": {}}
        for k, d in (("practice", practice), ("examples", examples)):
            for name, at in (("usual_line", 0.0), ("5_percent", line)):
                r["flagged"][f"{k}_{name}"] = {m: int((z[k][(d["meaning"] == m).to_numpy()] > at).sum()) for m in ("game", "real")}
        looks.append(r)
        print(n, seed, r, f"{time.time() - start:.0f}s", flush=True)

    opt = torch.optim.AdamW(model.parameters(), lr=2e-5)
    sched = get_scheduler("linear", optimizer=opt, num_warmup_steps=WARM_UP, num_training_steps=STEPS + 1)
    opt.step(), sched.step()  # the schedule starts at zero, so this skips a first step that would change nothing
    look(0)
    torch.manual_seed(seed)
    for step, j in zip(range(1, STEPS + 1), batches(len(texts), order)):
        model.train()
        loss_of(model(**encode([texts[k] for k in j])).logits[:, 0], y[torch.tensor(j)]).backward()
        opt.step(), sched.step(), opt.zero_grad()
        if step in LOOK:
            look(step)
    model.half().save_pretrained(FOLDER_MODEL)
    tok.save_pretrained(FOLDER_MODEL)
    del model, opt
    pushes = explain(f"own/{FOLDER_MODEL.name}")
    shutil.rmtree(FOLDER_MODEL)  # made above, and too large to keep one per run
    FOLDER.mkdir(parents=True, exist_ok=True)
    table.round(4).to_csv(out.with_suffix(".csv"), index=False)
    res = {"messages": n, "seed": seed, "toxic": int(y.sum()), "messages_with_kill": int(fit["text"].str.contains(r"\bkill", case=False).sum()), "times_each_message_is_used": round(STEPS * BATCH / n, 1),
           "minutes": round((time.time() - start) / 60, 1), "push_after_the_last_step": {k: round(float(v), 3) for k, v in pushes.items()}, "looks": looks}
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")


def report():
    before = explain("base")
    runs = sorted((json.loads(f.read_text(encoding="utf-8")) for f in FOLDER.glob("*_*.json")), key=lambda r: (r["messages"], r["seed"]))
    rows = [{"messages": r["messages"], "seed": r["seed"], "minutes": r["minutes"], "push_kept": {k: round(v / before[k], 2) for k, v in r["push_after_the_last_step"].items()}, "first": r["looks"][0], "last": r["looks"][-1],
             "auc_threats_practice_by_step": {x["step"]: x["auc_threats"]["practice"] for x in r["looks"]}, "validation_loss_by_step": {x["step"]: x["validation_loss"] for x in r["looks"]}} for r in runs]
    (OUT / "amount.json").write_text(json.dumps({"push_before_training": {k: round(float(v), 3) for k, v in before.items()}, "runs": rows}, indent=1), encoding="utf-8")
    for r in rows:
        print(json.dumps(r))


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report()
    else:
        torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 5)
        train(int(sys.argv[1]), int(sys.argv[2]))
