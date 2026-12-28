"""Pilot: does more League chat teach the filter to tell real threats from game talk?

Goes on training Toxic-BERT's own "toxic" output with N League messages. Only N changes: every run
has the same number of training steps, the same settings and messages from the same pool of matches. Smaller sets are inside
larger ones, with the same share of toxic messages. Small sets repeat their messages more often, which
cannot be avoided when the steps are equal.

The filter is measured at several steps of the same run, so nothing depends on when to stop. Step 0 is
the original filter, which is also the answer for N = 0. Changed after an audit on 22 December: before,
the runs stopped at different steps, and the number of steps changed together with N.

Two sets of sentences. "practice": written by the AI assistant, a rehearsal and not evidence. "study": the
author's pairs in data/chat/pairs_final.csv (pair;about;verb;game;real, the format of to_write.csv), each
pair once with "you" and once with "him". From every set come two controls: the same sentences with "meet"
in place of the verb, and only the words that differ between the two sides.

A third way, "keep", needs no sentences: it trains, keeps the filter in models/own/kept/ and measures the League
messages. When the author's pairs are ready, "score" reads the kept filters and measures the sentences in minutes.
It gives step 0 and the last step only, because the filters of the steps between are not kept.

Usage: uv run python pilot/chat/amount.py N SEED [practice|study|keep]     (skips a run that is already done)
       uv run python pilot/chat/amount.py score [practice|study]      (measures the sentences with the kept filters)
       uv run python pilot/chat/amount.py check [practice|study]      (looks for problems in the sentences)
       uv run python pilot/chat/amount.py report [practice|study] [kept]     (kept: the results of "score")
Writes to results/pilot/chat/amount/ or results/study/amount/: <N>_<SEED>.csv has the score of every message
and sentence at every step, <N>_<SEED>_push.csv the weight of the marked word in every sentence, and
<N>_<SEED>.json the summary. The trained filter is deleted. "keep" writes the same, without sentences, to
results/study/training/, and "score" writes to the folder kept/ instead of amount/. "report" writes a .json next to the folder.
"""
import difflib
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
SET = next((a for a in sys.argv[1:] if a in ("practice", "study", "keep")), "practice")
KEPT, TRAINED = ROOT / "models/own/kept", ROOT / "results/study/training"
FOLDER = TRAINED if SET == "keep" else (OUT if SET == "practice" else ROOT / "results/study") / ("kept" if {"score", "kept"} & set(sys.argv[1:]) else "amount")
FINAL = ROOT / "data/chat/pairs_final.csv"
wc.EXACT_UP_TO, wc.ORDERINGS = 9, 40  # words. Exact Shapley values up to 9 words, 40 orderings for longer sentences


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


def pairs():
    """One row per sentence: group, word (the verb as written), target ("you" or "him"), meaning and text."""
    if SET == "practice":
        return read(ROOT / "pilot/chat/pairs_practice.csv")
    d = pd.read_csv(FINAL, sep=";", encoding="utf-8-sig", keep_default_na=False)
    d = pd.concat([d.assign(meaning=m, text=d[m]) for m in ("game", "real")], ignore_index=True)
    return d.rename(columns={"pair": "group", "verb": "word", "about": "target"})[["group", "word", "target", "meaning", "text"]].map(lambda x: x.strip() if isinstance(x, str) else x)


def problems(d):
    """What would stop the training or spoil the measure. Better to know before the night than after."""
    found = [f"pair {g}, {a}, {m}: \"{t}\" must have the word \"{w}\" exactly once" for g, w, a, m, t in d[["group", "word", "target", "meaning", "text"]].itertuples(index=False) if t.split().count(w) != 1]
    sides = d.groupby(["group", "target", "meaning"]).size().unstack(["target", "meaning"], fill_value=0).reindex(columns=[(a, m) for a in ("you", "him") for m in ("game", "real")], fill_value=0)
    return found + [f"pair {g}: needs one game and one real sentence with \"you\", and the same with \"him\"" for g in sides.index[(sides != 1).any(axis=1)]]


def differing(d):
    """Each sentence with only the words that its other side does not have."""
    other = d.assign(meaning=d["meaning"].map({"game": "real", "real": "game"})).merge(d, on=["group", "target", "meaning"], how="left", suffixes=("", "_other"))["text_other"]
    keep = lambda a, b: " ".join(w for tag, i, j, _, _ in difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).get_opcodes() if tag != "equal" for w in a.split()[i:j])
    return [keep(a, b) for a, b in zip(d["text"], other)]


def sentences():
    """The pairs, their two controls, plain insults and the ten example pairs."""
    d, e = pairs(), pd.read_csv(ROOT / "data/chat/example_pairs.csv", sep=";", encoding="utf-8-sig")
    examples = pd.concat([e.assign(meaning=m, target=e["about"], text=e[m]) for m in ("game", "real")], ignore_index=True)[["pair", "target", "meaning", "text"]]
    harmless = d.assign(text=[" ".join("meet" if w == v else w for w in t.split()) for t, v in zip(d["text"], d["word"])])
    return {SET: d, "harmless_verb": harmless, "differing_words": d.assign(text=differing(d)), "insults": read(ROOT / "pilot/chat/insults_control.csv"), "examples": examples}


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
    """Weight of the marked word and of the rest, for every pair sentence and every plain insult."""
    flt, d = Filter(name), sentences()
    out = []
    for part in (SET, "insults"):
        word, rest = push(flt, d[part])
        out.append(pd.DataFrame({"part": part, "row": range(len(word)), "meaning": d[part].get("meaning", "insult"), "word": word, "rest": rest}))
    return pd.concat(out, ignore_index=True)


def averages(p):
    m = p.groupby("meaning")[["word", "rest"]].mean()
    return {"verb_game": m.word["game"], "verb_real": m.word["real"], "rest_game": m.rest["game"], "rest_real": m.rest["real"], "insult": m.word["insult"]}


def threat_auc(d, z):
    """Chance that a threat scores above game talk, apart for "him" and "you", then averaged."""
    return float(np.mean([roc_auc_score(d.loc[d["target"] == a, "meaning"] == "real", z[(d["target"] == a).to_numpy()]) for a in ("him", "you")]))


def loss_of(z, y, weight=torch.tensor([1.15, 1.0])):
    """The authors' weights: harmless 1.15, toxic 1."""
    return F.binary_cross_entropy_with_logits(z, y.float(), weight=weight[y], reduction="sum") / weight[y].sum()


def measure(step, z, parts):
    """The summary of one step. z has the log-odds of toxic of every row of every part. "keep" has no sentences."""
    val, test = parts["validation"], parts["test"]
    line = float(np.quantile(z["validation"][(val["y"] == 0).to_numpy()], 1 - FALSE_ALARMS))
    r = {"step": step, "validation_loss": round(float(loss_of(torch.tensor(z["validation"]), torch.tensor(val["y"].to_numpy()))), 4),
         "auc_toxic_test_messages": round(float(roc_auc_score(test["y"], z["test"])), 3), "auc_threats": {k: round(threat_auc(parts[k], z[k]), 3) for k in (SET, "harmless_verb", "differing_words", "examples") if k in parts},
         "alarm_line_at_5_percent": round(line, 2), "flagged": {}}
    for k in (SET, "examples"):
        for name, at in (("usual_line", 0.0), ("5_percent", line)):
            if k in parts:
                r["flagged"][f"{k}_{name}"] = {m: int((z[k][(parts[k]["meaning"] == m).to_numpy()] > at).sum()) for m in ("game", "real")}
    return r


def train(n, seed):
    out, keep = FOLDER / f"{n}_{seed}.json", SET == "keep"
    if out.exists():
        return print(out.name, "is already done")
    if not keep and problems(pairs()):
        raise SystemExit("\n".join(problems(pairs())))
    start, FOLDER_MODEL = time.time(), KEPT / f"{n}_{seed}" if keep else ROOT / f"models/own/amount_{n}_{seed}"
    # Separate random numbers for the messages, the batches and the dropout, so that one does not move the others.
    pick, order = np.random.default_rng([seed, 0]), np.random.default_rng([seed, 1])
    tok, model = BertTokenizerFast.from_pretrained(BASE), AutoModelForSequenceClassification.from_pretrained(BASE)
    fit, val, test = data("current")
    if not 0 < n <= len(fit):
        raise SystemExit(f"choose between 1 and {len(fit)} messages. The answer for 0 is step 0 of any run")
    fit = subset(fit, n, pick)
    texts, y = fit["text"].tolist(), torch.tensor(fit["y"].to_numpy())
    encode = lambda t: tok(list(t), padding=True, truncation=True, max_length=192, return_tensors="pt")
    parts = {"validation": val, "test": test, **({"insults": read(ROOT / "pilot/chat/insults_control.csv")} if keep else sentences())}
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
        r = measure(step, {k: np.asarray(z[(table["part"] == k).to_numpy()]) for k in parts}, parts)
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
    FOLDER.mkdir(parents=True, exist_ok=True)
    table.round(4).to_csv(out.with_suffix(".csv"), index=False)  # saved first, so a later error cannot lose the training
    model.half().save_pretrained(FOLDER_MODEL)
    tok.save_pretrained(FOLDER_MODEL)
    del model, opt
    res = {"messages": n, "seed": seed, "toxic": int(y.sum()), "messages_with_kill": int(fit["text"].str.contains(r"\bkill", case=False).sum()), "times_each_message_is_used": round(STEPS * BATCH / n, 1),
           "minutes": round((time.time() - start) / 60, 1), "looks": looks}
    if not keep:
        res["push_after_the_last_step"] = save_push(n, seed, f"own/{FOLDER_MODEL.name}")
        shutil.rmtree(FOLDER_MODEL)  # made above, and too large to keep one per run
        res["minutes"] = round((time.time() - start) / 60, 1)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")  # last, because this file says that the run is done


def save_push(n, seed, name):
    pushes = explain(name)
    pushes.round(4).to_csv(FOLDER / f"{n}_{seed}_push.csv", index=False)
    return {k: round(float(v), 3) for k, v in averages(pushes).items()}


def score():
    """Measures the sentences with every kept filter. The League messages were measured when it was trained."""
    if problems(pairs()):
        raise SystemExit("\n".join(problems(pairs())))
    todo = [f for f in sorted(TRAINED.glob("*_*.json")) if not (FOLDER / f.name).exists()]
    d, (_, val, test) = sentences(), data("current")
    parts, everything = {"validation": val, "test": test, **d}, [t for x in d.values() for t in x["text"]]
    table = pd.concat([pd.DataFrame({"part": k, "row": range(len(x))}) for k, x in d.items()], ignore_index=True)
    before = Filter("base").logit(everything)
    FOLDER.mkdir(parents=True, exist_ok=True)
    for f in todo:
        start, r = time.time(), json.loads(f.read_text(encoding="utf-8"))
        n, seed, name = r["messages"], r["seed"], f"own/kept/{f.stem}"
        league = pd.read_csv(f.with_suffix(".csv"))
        league = league.loc[league["part"].isin(["validation", "test"]), ["part", "row", "step_0", f"step_{STEPS}"]]
        t = pd.concat([league, table.assign(step_0=before, **{f"step_{STEPS}": Filter(name).logit(everything)})], ignore_index=True)
        looks = [measure(s, {k: t.loc[t["part"] == k, f"step_{s}"].to_numpy() for k in parts}, parts) for s in (0, STEPS)]
        t.round(4).to_csv(FOLDER / f"{f.stem}.csv", index=False)
        r.update(looks=looks, push_after_the_last_step=save_push(n, seed, name))
        (FOLDER / f.name).write_text(json.dumps(r, indent=1), encoding="utf-8")
        print(n, seed, looks[-1], f"{time.time() - start:.0f}s", flush=True)


def drawn_again(n, draws=10000):
    """How often each of n groups is drawn when n groups are drawn with replacement, as shares."""
    return np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), size=draws) / n


def interval(values, sizes):
    """95% interval, and a wider one for claims about "at some size", which give the result several chances."""
    q = lambda miss: [round(float(np.quantile(values, x)), 3) for x in (miss / 2, 1 - miss / 2)]
    return {"interval_95": q(0.05), "interval_for_all_sizes": q(0.05 / sizes)}


def threat_change(tables, part, sizes):
    """How much the last step moved the threat AUC, averaged over the trainings of one size. Whole groups are drawn again."""
    d = sentences()[part]
    at = {(a, m): d[(d["target"] == a) & (d["meaning"] == m)].sort_values("group").index for a in ("him", "you") for m in ("game", "real")}

    def wins(z):
        """Row: group of the threat. Column: group of the game sentence. 1 if the threat scores higher, 0.5 if equal."""
        return np.mean([np.sign(np.subtract.outer(z[at[a, "real"]], z[at[a, "game"]])) / 2 + 0.5 for a in ("him", "you")], axis=0)

    z = [t[t["part"] == part].reset_index(drop=True) for t in tables]
    gains = [wins(t[f"step_{STEPS}"].to_numpy()) - wins(t["step_0"].to_numpy()) for t in z]
    gain, times = np.mean(gains, axis=0), drawn_again(len(gains[0]))
    return {"change": round(float(gain.mean()), 3), "each_training": [round(float(g.mean()), 3) for g in gains], "own_twin_scores_lower_before_and_after": [round(float(np.mean([np.diag(wins(t[k].to_numpy())).mean() for t in z])), 3) for k in ("step_0", f"step_{STEPS}")],
            **interval(np.einsum("di,ij,dj->d", times, gain, times), sizes)}


def league_change(tables, test, sizes, draws=1000):
    """The same for toxic League messages. Whole matches are drawn again."""
    z = [t[t["part"] == "test"] for t in tables]
    match, y = pd.factorize(test["chatlog_id"])[0], test["y"].to_numpy()
    gain = lambda w: np.mean([roc_auc_score(y, t[f"step_{STEPS}"], sample_weight=w) - roc_auc_score(y, t["step_0"], sample_weight=w) for t in z])
    times = drawn_again(match.max() + 1, draws)
    return {"change": round(float(gain(np.ones(len(y)))), 3), **interval([gain(w[match] + 1e-12) for w in times], sizes)}


def report():
    before, test = averages(explain("base")), data("current")[2]
    runs = [json.loads(f.read_text(encoding="utf-8")) for f in FOLDER.glob("*_*.json")]
    sizes, out = sorted({r["messages"] for r in runs}), []
    for n in sizes:
        mine = sorted((r for r in runs if r["messages"] == n), key=lambda r: r["seed"])
        tables = [pd.read_csv(FOLDER / f"{n}_{r['seed']}.csv") for r in mine]
        mean = lambda f: round(float(np.mean([f(r) for r in mine])), 3)
        steps = [x["step"] for x in mine[0]["looks"]]
        flagged = lambda i: {k: {m: mean(lambda r: r["looks"][i]["flagged"][k][m]) for m in ("game", "real")} for k in mine[0]["looks"][i]["flagged"]}
        out.append({"messages": n, "seeds": [r["seed"] for r in mine], "minutes": mean(lambda r: r["minutes"]), "messages_with_kill": [r["messages_with_kill"] for r in mine],
                    "auc_toxic_league_messages": mean(lambda r: r["looks"][-1]["auc_toxic_test_messages"]), "league_change": league_change(tables, test, len(sizes)),
                    "auc_threats": mean(lambda r: r["looks"][-1]["auc_threats"][SET]), "threat_change": threat_change(tables, SET, len(sizes)),
                    "controls": {k: threat_change(tables, k, len(sizes)) for k in ("harmless_verb", "differing_words") if (tables[0]["part"] == k).any()},
                    "flagged_before": flagged(0), "flagged_after": flagged(-1), "push_kept": {k: round(mean(lambda r: r["push_after_the_last_step"][k]) / before[k], 2) for k in before},
                    "auc_threats_by_step": {steps[i]: mean(lambda r: r["looks"][i]["auc_threats"][SET]) for i in range(len(steps))}, "validation_loss_by_step": {steps[i]: mean(lambda r: r["looks"][i]["validation_loss"]) for i in range(len(steps))}})
    first = runs[0]["looks"][0]
    res = {"sentences": SET, "sentences_of_each_kind": int((pairs()["meaning"] == "real").sum()), "before_training": {"auc_toxic_league_messages": first["auc_toxic_test_messages"], "auc_threats": first["auc_threats"][SET], "push": {k: round(float(v), 3) for k, v in before.items()}}, "sizes": out}
    FOLDER.with_suffix(".json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for x in out:
        print(json.dumps(x))


if __name__ == "__main__":
    torch.set_num_threads(5)
    if sys.argv[1] == "report":
        report()
    elif sys.argv[1] == "check":
        print("\n".join(problems(pairs())) or f"no problems in {pairs()['group'].nunique()} pairs")
    elif sys.argv[1] == "score":
        score()
    else:
        train(int(sys.argv[1]), int(sys.argv[2]))
