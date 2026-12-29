"""The extra test of the plan, and the positive control of the study: can a few pairs teach the difference?

Grouped 5-fold cross-validation. The filters trained with all the League chat learn 32 more steps, from four folds of the
pairs ("with") or from League messages with the same number of toxic ones ("without"), and are tested on the fifth fold.
All the pairs with the same verb are in the same fold. Settings and reasons: docs/experiment-plan.md, "Extra test".

The program that trains prints no result. "report" stops until the author's prediction is in data/chat/prediction.txt.
Usage: uv run python pilot/chat/pairs_training.py study train 0,1,2,3,4   (seeds; finished trainings are skipped)
       uv run python pilot/chat/pairs_training.py study report
Writes results/study/pairs_training/ and results/study/pairs_training.json.
"""
import ctypes
import json
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score
from transformers import AutoModelForSequenceClassification, BertTokenizerFast, get_scheduler

import amount as a
from retrain import data

FOLDS, STEPS, WARM_UP, LEAGUE, EACH = 5, 32, 3, 48, 8
OUT, PREDICTION = a.ROOT / "results/study/pairs_training", a.ROOT / "data/chat/prediction.txt"
START = "7981"


def folds(d):
    """{pair: fold}. Verbs go from the one with most pairs to the one with fewest, each to the fold that has fewest pairs."""
    size = d.drop_duplicates("group").groupby("word").size().sort_index().sort_values(ascending=False, kind="stable")
    total, place = [0] * FOLDS, {}
    for verb, n in size.items():
        place[verb] = int(np.argmin(total))
        total[place[verb]] += int(n)
    return {g: place[v] for g, v in d.drop_duplicates("group")[["group", "word"]].itertuples(index=False)}


def cycle(n, size, rng):
    """Endless draws of one size. Everything is used once before anything is used again."""
    waiting = np.empty(0, dtype=int)
    while True:
        while len(waiting) < size:
            waiting = np.r_[waiting, rng.permutation(n)]
        yield waiting[:size]
        waiting = waiting[size:]


def game_is_open():
    return "League of Legends.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq League of Legends.exe"], capture_output=True, text=True, errors="ignore").stdout


def free_memory():
    class M(ctypes.Structure):
        _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in "abcdefg"]
    m = M()
    m.n = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.b / 2**30


def material(d, fit, fold, with_pairs, seed):
    """The 32 mini-batches as (text, label). The 48 League messages are the same with and without pairs."""
    rng, special = np.random.default_rng([seed, fold, 0]), np.random.default_rng([seed, fold, 1])
    league = list(zip(fit["text"], fit["y"]))
    if with_pairs:
        place = folds(d)
        mine = d[d["group"].map(place) != fold]
        toxic, harmless = ([(t, y) for t in mine.loc[mine["meaning"] == m, "text"]] for m, y in (("real", 1), ("game", 0)))
    else:
        toxic, harmless = ([x for x in league if x[1] == y] for y in (1, 0))
    draws = [cycle(len(x), n, r) for x, n, r in ((league, LEAGUE, rng), (toxic, EACH, special), (harmless, EACH, special))]
    for _ in range(STEPS):
        yield [x[i] for x, c in zip((league, toxic, harmless), draws) for i in next(c)]


def train(fold, seed, with_pairs, stop=game_is_open):
    """One training. Returns False if a League match started, so that it is done again later."""
    d, (fit, _, test) = a.sentences(), data("current")
    folder, start = a.KEPT / f"{START}_{seed}", time.time()
    tok, model = BertTokenizerFast.from_pretrained(folder), AutoModelForSequenceClassification.from_pretrained(folder, dtype=torch.float32)
    encode = lambda t: tok(list(t), padding=True, truncation=True, max_length=192, return_tensors="pt")

    @torch.no_grad()
    def scores(texts):
        model.eval()
        order, z = np.argsort([len(t) for t in texts]), np.empty(len(texts))
        for i in range(0, len(texts), 128):
            z[order[i:i + 128]] = model(**encode([texts[k] for k in order[i:i + 128]])).logits[:, 0].numpy()
        return z

    held = d[a.SET]["group"].map(folds(d[a.SET])).to_numpy() == fold
    parts = {"pairs": d[a.SET][held], "meet": d["harmless_verb"][held], "test": test}
    table = pd.concat([pd.DataFrame({"part": k, "row": x.index if k != "test" else range(len(x))}) for k, x in parts.items()], ignore_index=True)
    before = {k: scores(list(parts[k]["text"])) for k in ("pairs", "meet")}
    table["before"] = np.r_[before["pairs"], before["meet"], np.full(len(test), np.nan)]  # League: in results/study/training
    opt = torch.optim.AdamW(model.parameters(), lr=a.RATE)
    sched = get_scheduler("linear", optimizer=opt, num_warmup_steps=WARM_UP, num_training_steps=STEPS + 1)
    opt.step(), sched.step()  # as in the main training: skips a first step that would change nothing
    torch.manual_seed(1000 * seed + fold)
    for step, batch in enumerate(material(d[a.SET], fit, fold, with_pairs, seed)):
        if step % 4 == 0 and stop():
            return False
        model.train()
        loss = a.loss_of(model(**encode([t for t, _ in batch])).logits[:, 0], torch.tensor([int(y) for _, y in batch]))
        loss.backward()
        opt.step(), sched.step(), opt.zero_grad()
    table["after"] = np.concatenate([scores(list(x["text"])) for x in parts.values()])
    OUT.mkdir(parents=True, exist_ok=True)
    name = f"{'with' if with_pairs else 'without'}_{fold}_{seed}"
    table.round(4).to_csv(OUT / f"{name}.tmp", index=False)
    (OUT / f"{name}.tmp").replace(OUT / f"{name}.csv")
    print(time.strftime("%H:%M"), name, f"saved, {time.time() - start:.0f}s", flush=True)
    return True


def queue(seeds):
    scored = {json.loads(f.read_text(encoding="utf-8")).get("sentences") for f in (a.ROOT / "results/study/kept").glob("*_*.json")}
    if scored != {a.fingerprint()}:
        sys.exit("the main scoring comes first, and the sentences cannot change after it")
    for seed in seeds:
        for fold in range(FOLDS):
            for with_pairs in (True, False):
                name = OUT / f"{'with' if with_pairs else 'without'}_{fold}_{seed}.csv"
                while not name.exists():
                    while game_is_open() or free_memory() < 4.3:
                        time.sleep(30)
                    train(fold, seed, with_pairs)
    print("all done", flush=True)


def report(folder=OUT):
    """Threats against game sentences of their own fold only. Every pair counts the same. Pairs are drawn again inside each fold."""
    if folder == OUT and not (PREDICTION.exists() and PREDICTION.read_bytes().strip()):
        sys.exit("the author has to write the prediction first, in data/chat/prediction.txt")
    d, (_, _, test) = a.pairs(), data("current")
    place, runs = folds(d), {}
    # The words that only the threat has ("address", "irl"). Is any of them also in a threat of the folds that were learned?
    only = {g: set(" ".join(x.loc[x["meaning"] == "real", "text"]).split()) - set(" ".join(x.loc[x["meaning"] == "game", "text"]).split()) for g, x in d.groupby("group")}
    new_place = sorted((g for g in only if not any(only[g] & only[h] for h in only if place[h] != place[g])), key=int)
    for f in sorted(folder.glob("with*_?_?.csv")):
        which, fold, seed = f.stem.split("_")
        runs[which, int(fold), int(seed)] = pd.read_csv(f)
    seeds = sorted({s for _, _, s in runs})
    seeds = [s for s in seeds if all((w, k, s) in runs for w in ("with", "without") for k in range(FOLDS))]
    if not seeds:
        sys.exit("no seed has all its folds yet")
    groups = [sorted(g for g in place if place[g] == k) for k in range(FOLDS)]
    n, rng = len(place), np.random.default_rng(0)
    times = [np.vstack([np.full(len(g), 1 / len(g)), rng.multinomial(len(g), np.full(len(g), 1 / len(g)), size=10000) / len(g)]) for g in groups]

    def number(part, which, column):
        """One value for each draw; the first is the real one."""
        total = 0
        for k, g in enumerate(groups):
            wins = []
            for s in seeds:
                t = runs[which, k, s]
                t = t[t["part"] == part].set_index("row")[column]
                x = d.loc[t.index].assign(z=t).set_index(["target", "meaning", "group"])["z"].sort_index()
                wins += [(np.sign(np.subtract.outer(x.loc[who, "real"][g].to_numpy(), x.loc[who, "game"][g].to_numpy())) + 1) / 2 for who in ("you", "him")]
            total = total + len(g) / n * np.einsum("di,ij,dj->d", times[k], np.mean(wins, axis=0), times[k])
        return total

    say = lambda v: {"value": round(float(v[0]), 3), "interval_95": [round(float(np.quantile(v[1:], q)), 3) for q in (0.025, 0.975)]}
    v = {(p, w): number(p, w, "after") for p in ("pairs", "meet") for w in ("with", "without")}
    match, y = pd.factorize(test["chatlog_id"])[0], test["y"].to_numpy()
    draws = np.vstack([np.ones(match.max() + 1), a.drawn_again(match.max() + 1, 1000)])
    z = {w: [runs[w, k, s].query("part == 'test'")["after"].to_numpy() for k in range(FOLDS) for s in seeds] for w in ("with", "without")}
    auc = {w: np.array([np.mean([roc_auc_score(y, q, sample_weight=t[match] + 1e-12) for q in z[w]]) for t in draws[:301]]) for w in z}
    res = {"seeds": seeds, "pairs_in_each_fold": [len(g) for g in groups], "verbs_in_each_fold": [sorted(set(d.loc[d["group"].isin(g), "word"])) for g in groups],
           "pairs_whose_threat_words_were_not_learned": new_place,
           # Levels without an interval: with 6 pairs in a fold, drawing them again gives levels that are too high. The effects are right.
           "before": round(float(number("pairs", "with", "before")[0]), 3), "with_pairs": round(float(v["pairs", "with"][0]), 3), "without_pairs": round(float(v["pairs", "without"][0]), 3), "effect_of_the_pairs": say(v["pairs", "with"] - v["pairs", "without"]),
           "effect_with_meet": say(v["meet", "with"] - v["meet", "without"]), "effect_minus_meet": say(v["pairs", "with"] - v["pairs", "without"] - v["meet", "with"] + v["meet", "without"]),
           "league_with": say(auc["with"]), "league_without": say(auc["without"]), "league_effect": say(auc["with"] - auc["without"])}
    if folder == OUT:
        OUT.with_suffix(".json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    torch.set_num_threads(5)
    if a.SET != "study":
        sys.exit(__doc__)
    queue([int(s) for s in sys.argv[3].split(",")]) if sys.argv[2] == "train" else report()
