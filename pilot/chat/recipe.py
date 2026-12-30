"""Trains like the authors of L2DTnH, on our clean split, and does the same checks as the main study. Added after the results.

The rules are in docs/experiment-plan.md ("Extra comparison: the authors' way of training"), written before the first training.
Copied from their script finetune_english_only.py: a new output layer with two answers, up to 6 epochs, early stopping after 2
epochs without improvement, the best epoch is kept, learning rate 0.00002 that falls without warm-up, batches of 64, weights 1.15 and 1.
Not copied, because it would be data leakage: they choose the epoch and the alarm line on the test. Here the epoch is chosen on
the validation messages, and the test is read once, after the training ends. Three small differences more: the validation loss is one
weighted mean over all the messages, the seeds are 0 to 4 and not 42, and the text is read as UTF-8 and not as latin1.
score() and report() were corrected after the 15 trainings and before any score (folder of the filters, name of the result, and a
check that the sentences are the ones of the main study). The training is the same.

Each training reads the same messages as the training of the main study with the same size and seed.

Usage: uv run python pilot/chat/recipe.py train N SEED     (skips a training that is already done)
       uv run python pilot/chat/amount_queue.py recipe 0,1,2,3,4     (all the trainings, one at a time)
       uv run python pilot/chat/recipe.py score study      (reads the pairs with the trained filters)
       uv run python pilot/chat/recipe.py report study
Writes models/own/recipe/<N>_<SEED>/ and, in results/study/recipe/, <N>_<SEED>.csv (League scores), _steps.csv (every step), .json
(the summary, last) and _pairs.csv (the sentences). "report" writes results/study/recipe.json. Scores are log-odds of toxic.
"""
import copy
import json
import math
import sys
import time

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score
from transformers import AutoConfig, AutoModelForSequenceClassification, BertTokenizerFast, get_scheduler

import amount as a
from chair import fast_auc
from explain import Filter
from retrain import BASE, BATCH, data
from study_output import answer

EPOCHS, PATIENCE, RATE, WEIGHT = 6, 2, 2e-5, torch.tensor([1.15, 1.0])
SIZES, SEEDS = (1000, 2000, 7981), range(5)
MODELS, FOLDER, MAIN = a.ROOT / "models/own/recipe", a.ROOT / "results/study/recipe", a.ROOT / "results/study/training"
LAST = f"step_{a.STEPS}"  # the name that the functions of the main study expect for "after the training"


def made_with():
    """The versions, the files and the settings, like in the main study, but with the settings of this recipe."""
    r = a.made_with()
    r["code_sha256"]["recipe.py"] = a.hashlib.sha256(a.Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    r["settings"] = {"output": "new, two answers", "most_epochs": EPOCHS, "stops_after_epochs_without_improvement": PATIENCE, "kept": "epoch with the lowest validation loss", "warm_up_steps": 0, "highest_learning_rate": RATE,
                     "batch": BATCH, "weight_harmless": 1.15, "weight_toxic": 1.0, "optimiser": "AdamW, weight decay 0.01", "longest_message_in_tokens": 192}
    return r


def train(n, seed):
    out = FOLDER / f"{n}_{seed}.json"
    if out.exists():
        return print(out.name, "is already done")
    start, began, recipe = time.time(), time.strftime("%Y-%m-%d %H:%M"), made_with()
    pick, order = np.random.default_rng([seed, 0]), np.random.default_rng([seed, 1])  # "pick" is the same as in amount.py
    torch.manual_seed(seed)  # the new output layer starts with random numbers
    tok = BertTokenizerFast.from_pretrained(BASE)
    config = AutoConfig.from_pretrained(BASE, num_labels=2, problem_type="single_label_classification")
    model = AutoModelForSequenceClassification.from_pretrained(BASE, config=config, ignore_mismatched_sizes=True)
    fit, val, test = data("current")
    fit = a.subset(fit, n, pick)
    texts, y, ids = fit["text"].tolist(), torch.tensor(fit["y"].to_numpy()), fit["id"].astype(str).to_numpy()
    encode = lambda t: tok(list(t), padding=True, truncation=True, max_length=192, return_tensors="pt")

    @torch.no_grad()
    def read(messages):
        """The two answers of the filter, harmless and toxic, for each message."""
        model.eval()
        by_length, z = np.argsort([len(t) for t in messages]), torch.empty(len(messages), 2)
        for i in range(0, len(messages), 128):
            j = by_length[i:i + 128]
            z[j] = model(**encode([messages[k] for k in j])).logits
        return z

    opt = torch.optim.AdamW(model.parameters(), lr=RATE)
    per_epoch = math.ceil(n / BATCH)
    sched = get_scheduler("linear", optimizer=opt, num_warmup_steps=0, num_training_steps=EPOCHS * per_epoch)
    steps, epochs, best, wait, kept = [], [], math.inf, 0, None
    for epoch in range(1, EPOCHS + 1):
        model.train()
        shuffled = order.permutation(n)
        for i in range(0, n, BATCH):
            j = shuffled[i:i + BATCH]
            loss = F.cross_entropy(model(**encode([texts[k] for k in j])).logits, y[torch.tensor(j)], weight=WEIGHT)
            loss.backward()
            steps.append({"epoch": epoch, "step": len(steps) + 1, "learning_rate": opt.param_groups[0]["lr"], "error": round(loss.item(), 5), "toxic_in_batch": int(y[torch.tensor(j)].sum()), "message_ids": " ".join(ids[j])})
            opt.step(), sched.step(), opt.zero_grad()
        z, truth = read(val["text"].tolist()), torch.tensor(val["y"].to_numpy())
        error = float(F.cross_entropy(z, truth, weight=WEIGHT))
        epochs.append({"epoch": epoch, "validation_loss": round(error, 4), "validation_auc": round(float(roc_auc_score(truth, z[:, 1] - z[:, 0])), 3)})
        print(n, seed, epochs[-1], f"{time.time() - start:.0f}s", flush=True)
        if error < best:
            best, wait, kept, best_epoch = error, 0, copy.deepcopy(model.state_dict()), epoch
        else:
            wait += 1
            if wait >= PATIENCE:
                break
    model.load_state_dict(kept)
    scores = pd.concat([pd.DataFrame({"part": k, "row": range(len(d)), LAST: (z := read(d["text"].tolist()))[:, 1].numpy() - z[:, 0].numpy()}) for k, d in (("validation", val), ("test", test))], ignore_index=True)
    FOLDER.mkdir(parents=True, exist_ok=True)
    scores.round(4).to_csv(out.with_suffix(".csv"), index=False)
    pd.DataFrame(steps).to_csv(FOLDER / f"{n}_{seed}_steps.csv", index=False)
    model.half().save_pretrained(MODELS / f"{n}_{seed}")
    tok.save_pretrained(MODELS / f"{n}_{seed}")
    out.write_text(json.dumps({"messages": n, "seed": seed, "toxic": int(y.sum()), "began": began, "minutes": round((time.time() - start) / 60, 1), "kept_epoch": best_epoch, "steps_of_the_kept_filter": best_epoch * per_epoch,
                               "steps_done": len(steps), "epochs": epochs, "made_with": recipe, "trained_filter_sha256": a.sha(MODELS / f"{n}_{seed}/model.safetensors")}, indent=1), encoding="utf-8")


def trained():
    return {(r["messages"], r["seed"]): r for r in (json.loads(f.read_text(encoding="utf-8")) for f in FOLDER.glob("*_?.json"))}


def same_sentences():
    """The sentences must be the ones that the filters of the main study read."""
    if a.fingerprint() != json.loads((a.ROOT / "results/study/kept/1000_0.json").read_text(encoding="utf-8"))["sentences"]:
        raise SystemExit("the sentences are not the ones of the main study")


def score():
    """Only after all the trainings, so that nobody sees a threat number while a training is still open."""
    missing = [(n, s) for n in SIZES for s in SEEDS if (n, s) not in trained()]
    if missing or a.SET != "study" or a.all_problems():
        raise SystemExit(f"not ready: trainings missing {missing}, problems {a.all_problems() if a.SET == 'study' else 'write study at the end'}")
    same_sentences()
    d = a.sentences()
    table, texts = pd.concat([pd.DataFrame({"part": k, "row": range(len(x))}) for k, x in d.items()], ignore_index=True), [t for x in d.values() for t in x["text"]]
    before = Filter("base").logit(texts)
    for n, seed in sorted(trained()):
        table.assign(step_0=before, **{LAST: Filter(MODELS / f"{n}_{seed}").logit(texts)}).round(4).to_csv(FOLDER / f"{n}_{seed}_pairs.csv", index=False)
        print("scored", n, seed, flush=True)


def at_line(y, z, line):
    flag = z > line
    hit = int((flag & (y == 1)).sum())
    return {"recall": hit / (y == 1).sum(), "precision": hit / max(1, flag.sum()), "f1": 2 * hit / (flag.sum() + (y == 1).sum()), "false_alarms": float(flag[y == 0].mean())}


def league_numbers(tables, column, val, test):
    """AUC, recall, precision, F1 and share of harmless messages flagged, averaged over the trainings."""
    y, harmless, runs = test["y"].to_numpy(), (val["y"] == 0).to_numpy(), []
    for t in tables:
        v, z = (t.loc[t["part"] == p, column].to_numpy() for p in ("validation", "test"))
        lines = {"usual_line": 0.0, "5_percent": float(np.quantile(v[harmless], 1 - a.FALSE_ALARMS))}
        runs.append({"auc": roc_auc_score(y, z), **{f"{name}_{k}": x for name, line in lines.items() for k, x in at_line(y, z, line).items()}})
    return {k: round(float(np.mean([r[k] for r in runs])), 3) for k in runs[0]} | {"auc_each": [round(float(r["auc"]), 3) for r in runs]}


def better_league(new, old, test, sizes, draws=10000):
    """AUC of this recipe minus AUC of the main study, same size and seeds. Whole matches are drawn again."""
    y, match = test["y"].to_numpy(), pd.factorize(test["chatlog_id"])[0]
    z = [[t.loc[t["part"] == "test", LAST].to_numpy() for t in tables] for tables in (new, old)]
    gap = lambda w: np.mean([fast_auc(y, x, w) for x in z[0]]) - np.mean([fast_auc(y, x, w) for x in z[1]])
    return {"change": round(float(gap(np.ones(len(y)))), 3), **a.interval([gap(w[match] + 1e-12) for w in a.drawn_again(match.max() + 1, draws)], sizes)}


def each_filter(tables, val):
    """How many threats and game sentences each filter flags, and how many threats the five do not judge in the same way."""
    d, res = a.sentences()[a.SET], {}
    real, harmless = (d["meaning"] == "real").to_numpy(), (val["y"] == 0).to_numpy()
    for name in ("usual_line", "5_percent"):
        flags = np.array([t.loc[t["part"] == a.SET, LAST].to_numpy() > (0 if name == "usual_line" else np.quantile(t.loc[t["part"] == "validation", LAST].to_numpy()[harmless], 1 - a.FALSE_ALARMS)) for t in tables])
        res[name] = {"threats": flags[:, real].sum(1).tolist(), "game_sentences": flags[:, ~real].sum(1).tolist(), "threats_not_all_filters_agree": int((flags[:, real].any(0) & ~flags[:, real].all(0)).sum()), "of": int(real.sum())}
    return res


def report():
    if a.SET != "study":
        raise SystemExit("write study at the end")
    same_sentences()
    runs, (_, val, test), k, out = trained(), data("current"), len(SIZES), []
    for n in SIZES:
        main = [pd.read_csv(MAIN / f"{n}_{s}.csv") for s in SEEDS]
        league = [pd.read_csv(FOLDER / f"{n}_{s}.csv").merge(m[["part", "row", "step_0"]], on=["part", "row"], validate="1:1") for s, m in zip(SEEDS, main)]
        tables = [pd.concat([t, pd.read_csv(FOLDER / f"{n}_{s}_pairs.csv")], ignore_index=True) for s, t in zip(SEEDS, league)]
        both = lambda part: [round(float(np.mean([a.threat_auc(a.sentences()[part], t.loc[t["part"] == part, c].to_numpy()) for t in tables])), 3) for c in ("step_0", LAST)]
        out.append({"messages": n, "seeds": list(SEEDS), "kept_epoch": [runs[n, s]["kept_epoch"] for s in SEEDS], "steps_of_the_kept_filter": [runs[n, s]["steps_of_the_kept_filter"] for s in SEEDS], "minutes": [runs[n, s]["minutes"] for s in SEEDS],
                    "league": {"original": league_numbers(main[:1], "step_0", val, test), "main_study": league_numbers(main, LAST, val, test), "this_recipe": league_numbers(league, LAST, val, test)},
                    "league_better_than_main_study": better_league(league, main, test, k), "league_change": a.league_change(tables, test, k),
                    "auc_threats_before_and_after": both(a.SET), "auc_meet_before_and_after": both("harmless_verb"), "threat_change": a.threat_change(tables, a.SET, k), "meet_change": a.threat_change(tables, "harmless_verb", k),
                    "threat_change_minus_harmless_verb": a.threat_change(tables, a.SET, k, minus="harmless_verb"), "flag_change": a.flag_change(tables, val, k), "each_filter": each_filter(tables, val)})
    said = {}
    for margin in (0.10, 0.05):
        r = answer(out, margin)  # the same rule as the main study. Its words about "six sizes" and "30 trainings" are not about this comparison
        said[f"{margin:g}"] = {x: r[x] for x in ("answer", "in_words", "sizes_where_both_rise", "with_meet", "highest_top_of_the_95_intervals")}
    res = {"rule_of_the_three_answers": said, "sizes": out}
    part = FOLDER.with_suffix(".tmp")  # results/study/recipe.json, or longer.json when longer.py calls this
    part.write_text(json.dumps(res, indent=1), encoding="utf-8")
    part.replace(FOLDER.with_suffix(".json"))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    torch.set_num_threads(5)
    if sys.argv[1] == "train":
        train(int(sys.argv[2]), int(sys.argv[3]))
    else:
        {"score": score, "report": report}[sys.argv[1]]()
