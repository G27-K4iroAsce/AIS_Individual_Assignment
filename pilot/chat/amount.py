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
It gives step 0 and the last step only, because the filters of the steps between are not kept. The scores come first
and the weights of the words after, because the weights take much longer. Once scored, the sentences cannot change:
"score" and "report" stop if they did.

Rows with "hidden" in the column note are threats hidden in game words, without a violent verb. They are written once,
measured apart, and never enter the main number.

Usage: uv run python pilot/chat/amount.py N SEED [practice|study|keep]     (skips a run that is already done)
       uv run python pilot/chat/amount.py score [practice|study]      (measures the sentences with the kept filters)
       uv run python pilot/chat/amount.py check [practice|study]      (looks for problems in the sentences)
       uv run python pilot/chat/amount.py report [practice|study] [kept]     (kept: the results of "score")
       uv run python pilot/chat/amount.py repeat      (are the kept trainings the same as in the rehearsal?)
       uv run python pilot/chat/amount.py record      (writes results/study/training/record.md, one row per training)
Writes to results/pilot/chat/amount/ or results/study/amount/: <N>_<SEED>.csv has the score of every message
and sentence at every step, <N>_<SEED>_push.csv the weight of the marked word in every sentence, and
<N>_<SEED>.json the summary, <N>_<SEED>_steps.csv every training step: learning rate, error and the messages used
(their number in the dataset, never the text). The trained filter is deleted. "keep" writes the same, without sentences, to
results/study/training/, and "score" writes to the folder kept/ instead of amount/. "report" writes a .json next to the folder.
"""
import difflib
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
import transformers
from sklearn.metrics import roc_auc_score
from transformers import AutoModelForSequenceClassification, BertTokenizerFast, get_scheduler

import word_change as wc
from analyse import OUT, RAW, ROOT, read
from explain import Filter
from my_pairs import read as read_table, words_about
from retrain import BASE, BATCH, data

STEPS, WARM_UP, RATE = 128, 13, 2e-5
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
    d = final()
    return d.loc[d["note"] != "hidden", ["group", "word", "target", "meaning", "text"]].reset_index(drop=True)


def final():
    """The author's table, one row per sentence. First all the game sentences, then all the threats, in the same order."""
    d = read_table(FINAL)
    d = d.assign(note=d["note"].str.lower() if "note" in d else "")
    d = pd.concat([d.assign(meaning=m, text=d[m]) for m in ("game", "real")], ignore_index=True)
    return d.rename(columns={"pair": "group", "verb": "word", "about": "target"})


def hidden():
    """The extra set, or None."""
    if SET != "study":
        return None
    d = final()
    d = d.loc[d["note"] == "hidden", ["group", "word", "target", "meaning", "text"]].reset_index(drop=True)
    return d if len(d) else None


def problems(d):
    """What would stop the training or spoil the measure. Better to know before the night than after."""
    found = [f"pair {g}, {a}, {m}: \"{t}\" must have the word \"{w}\" exactly once" for g, w, a, m, t in d[["group", "word", "target", "meaning", "text"]].itertuples(index=False) if t.split().count(w) != 1]
    sides = d.groupby(["group", "target", "meaning"]).size().unstack(["target", "meaning"], fill_value=0).reindex(columns=[(a, m) for a in ("you", "him") for m in ("game", "real")], fill_value=0)
    return found + [f"pair {g}: needs one game and one real sentence with \"you\", and the same with \"him\"" for g in sides.index[(sides != 1).any(axis=1)]]


def doubts():
    """What only the author can decide, shown by "check" and never a reason to stop."""
    d = pairs()
    return [f"pair {g}, {a}, {m}: \"{t}\" should talk about \"{a}\"" for g, a, m, t in d[["group", "target", "meaning", "text"]].itertuples(index=False) if words_about(t) != {a}] if SET == "study" else []


def all_problems():
    """The same for the main pairs and the hidden threats. After the scoring nothing can be corrected, so look before."""
    h = hidden()
    if SET == "practice":
        return problems(pairs())
    d = pd.concat([pairs(), h]).reset_index(drop=True)
    same = [f"written twice: \"{t}\" (pairs {', '.join(sorted(set(x['group'])))})" for t, x in d.groupby(d["text"].str.lower()) if len(x) > 1]
    same += [f"\"{t}\": the number of the pair is missing" for g, t in zip(d["group"], d["text"]) if g == ""]
    if h is None:
        return problems(pairs()) + same
    once = [f"hidden pair {g}, {m}: \"{t}\" must have the word \"{w}\" exactly once" for g, w, m, t in h[["group", "word", "meaning", "text"]].itertuples(index=False) if t.split().count(w) != 1]
    twice = [f"hidden pair {g}: written more than once, or with the number of a main pair" for g in h.loc[h.duplicated(["group", "meaning"]) | h["group"].isin(pairs()["group"]), "group"].unique()]
    return problems(pairs()) + once + twice + same


def fingerprint():
    """Changes when any sentence, verb or order changes."""
    return hashlib.sha256(pd.concat([pairs(), hidden()]).to_csv(index=False).encode("utf-8")).hexdigest()[:12]


def differing(d):
    """Each sentence with only the words that its other side does not have."""
    other = d.assign(meaning=d["meaning"].map({"game": "real", "real": "game"})).merge(d, on=["group", "target", "meaning"], how="left", suffixes=("", "_other"))["text_other"]
    keep = lambda a, b: " ".join(w for tag, i, j, _, _ in difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).get_opcodes() if tag != "equal" for w in a.split()[i:j])
    return [keep(a, b) for a, b in zip(d["text"], other)]


def sentences():
    """The pairs, their two controls, plain insults, the ten example pairs and the hidden threats."""
    d, e = pairs(), pd.read_csv(ROOT / "data/chat/example_pairs.csv", sep=";", encoding="utf-8-sig")
    examples = pd.concat([e.assign(meaning=m, target=e["about"], text=e[m]) for m in ("game", "real")], ignore_index=True)[["pair", "target", "meaning", "text"]]
    harmless = d.assign(text=[" ".join("meet" if w == v else w for w in t.split()) for t, v in zip(d["text"], d["word"])])
    extra = {} if hidden() is None else {"hidden": hidden()}
    return {SET: d, "harmless_verb": harmless, "differing_words": d.assign(text=differing(d)), "insults": read(ROOT / "pilot/chat/insults_control.csv"), "examples": examples, **extra}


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
    if "hidden" in parts:
        game, real = (z["hidden"][(parts["hidden"]["meaning"] == m).to_numpy()] for m in ("game", "real"))
        r["hidden_threats"] = {"pairs": len(real), "auc": round(float(roc_auc_score(np.r_[np.zeros(len(game)), np.ones(len(real))], np.r_[game, real])), 3), "own_twin_scores_lower": int((real > game).sum()),
                               "threats_flagged_usual_line": int((real > 0).sum()), "game_flagged_usual_line": int((game > 0).sum()), "threats_flagged_5_percent": int((real > line).sum()), "game_flagged_5_percent": int((game > line).sum())}
    return r


sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()


def made_with():
    """Everything needed to repeat a training: versions, files, code and settings. Only what can change a training is here,
    so that two different recipes always mean something. The code is compared without the line endings, which git may change."""
    code = lambda name: hashlib.sha256((Path(__file__).parent / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return {"python": platform.python_version(), **{m.__name__: m.__version__ for m in (torch, transformers, np, pd)}, "processor_threads": torch.get_num_threads(),
            "code_sha256": {name: code(name) for name in ("amount.py", "retrain.py", "analyse.py")},
            "sha256": {p.name: sha(p) for p in (BASE / "model.safetensors", *sorted(RAW.glob("2_16000_*.csv")))},
            "settings": {"steps": STEPS, "warm_up_steps": WARM_UP, "highest_learning_rate": RATE, "batch": BATCH, "weight_harmless": 1.15, "weight_toxic": 1.0, "optimiser": "AdamW, weight decay 0.01", "longest_message_in_tokens": 192}}


def train(n, seed):
    out, keep = FOLDER / f"{n}_{seed}.json", SET == "keep"
    if out.exists():
        return print(out.name, "is already done")
    if not keep and all_problems():
        raise SystemExit("\n".join(all_problems()))
    began, recipe, steps = time.strftime("%Y-%m-%d %H:%M"), made_with(), []
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    start, FOLDER_MODEL = time.time(), KEPT / f"{n}_{seed}" if keep else ROOT / f"models/own/amount_{n}_{seed}"
    # Separate random numbers for the messages, the batches and the dropout, so that one does not move the others.
    pick, order = np.random.default_rng([seed, 0]), np.random.default_rng([seed, 1])
    tok, model = BertTokenizerFast.from_pretrained(BASE), AutoModelForSequenceClassification.from_pretrained(BASE)
    fit, val, test = data("current")
    if not 0 < n <= len(fit):
        raise SystemExit(f"choose between 1 and {len(fit)} messages. The answer for 0 is step 0 of any run")
    fit = subset(fit, n, pick)
    texts, y, ids = fit["text"].tolist(), torch.tensor(fit["y"].to_numpy()), fit["id"].astype(str).to_numpy()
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

    opt = torch.optim.AdamW(model.parameters(), lr=RATE)
    sched = get_scheduler("linear", optimizer=opt, num_warmup_steps=WARM_UP, num_training_steps=STEPS + 1)
    opt.step(), sched.step()  # the schedule starts at zero, so this skips a first step that would change nothing
    look(0)
    torch.manual_seed(seed)
    for step, j in zip(range(1, STEPS + 1), batches(len(texts), order)):
        model.train()
        loss = loss_of(model(**encode([texts[k] for k in j])).logits[:, 0], y[torch.tensor(j)])
        loss.backward()
        steps.append({"step": step, "learning_rate": opt.param_groups[0]["lr"], "error": round(loss.item(), 5), "toxic_in_batch": int(y[torch.tensor(j)].sum()), "message_ids": " ".join(ids[j])})
        opt.step(), sched.step(), opt.zero_grad()
        if step in LOOK:
            look(step)
    FOLDER.mkdir(parents=True, exist_ok=True)
    table.round(4).to_csv(out.with_suffix(".csv"), index=False)  # saved first, so a later error cannot lose the training
    pd.DataFrame(steps).to_csv(FOLDER / f"{n}_{seed}_steps.csv", index=False)
    model.half().save_pretrained(FOLDER_MODEL)
    tok.save_pretrained(FOLDER_MODEL)
    del model, opt
    res = {"messages": n, "seed": seed, "toxic": int(y.sum()), "messages_with_kill": int(fit["text"].str.contains(r"\bkill", case=False).sum()), "times_each_message_is_used": round(STEPS * BATCH / n, 1),
           "began": began, "last_commit": commit, "minutes": round((time.time() - start) / 60, 1), "made_with": recipe, "trained_filter_sha256": sha(FOLDER_MODEL / "model.safetensors"), "looks": looks}
    if not keep:
        res["sentences"] = fingerprint()
        res["push_after_the_last_step"] = save_push(n, seed, f"own/{FOLDER_MODEL.name}")
        shutil.rmtree(FOLDER_MODEL)  # made above, and too large to keep one per run
        res["minutes"] = round((time.time() - start) / 60, 1)
    save(out.stem, res)  # last, because this file says that the run is done
    if keep:
        try:
            record()
        except Exception as error:  # the training is saved. A problem in the table must not make it look failed
            print("the training is saved, but record.md was not written:", repr(error)[:200], flush=True)


def record():
    """The record of the trainings, written again after each one, so that nobody has to copy numbers by hand."""
    runs = sorted((json.loads(f.read_text(encoding="utf-8")) for f in TRAINED.glob("*_*.json")), key=lambda r: (r["messages"], r["seed"]))
    if not runs:
        raise SystemExit("no training is finished yet")
    rows, recipes = [], {json.dumps(r["made_with"]): r["made_with"] for r in runs}
    for r in runs:
        error, val = pd.read_csv(TRAINED / f"{r['messages']}_{r['seed']}_steps.csv")["error"], {x["step"]: x["validation_loss"] for x in r["looks"]}
        low = min(val, key=val.get)
        rows.append([f"{r['messages']:,}", r["seed"], r["toxic"], r["times_each_message_is_used"], r["began"], r["minutes"], f"{error.head(8).mean():.3f}", f"{error.tail(8).mean():.3f}",
                     f"{val[0]:.3f}", f"{val[low]:.3f} (step {low})", f"{val[max(val)]:.3f}", f"{r['looks'][0]['auc_toxic_test_messages']:.3f}", f"{r['looks'][-1]['auc_toxic_test_messages']:.3f}", f"`{r['trained_filter_sha256'][:12]}`"])
    names = ["Messages", "Seed", "Toxic", "Times each is read", "Began", "Minutes", "Error, first 8 steps", "Error, last 8 steps", "Validation error before", "Lowest", "After step 128", "Toxic League messages before (AUC)", "After", "Fingerprint of the filter"]
    line = lambda cells: "| " + " | ".join(map(str, cells)) + " |"
    text = ["# Record of the trainings", "", f"Written by `amount.py record`. {len(runs)} of 30 trainings finished. What each step does is in [training-steps.md](../../../docs/training-steps.md).", "", line(names), line(["---"] * len(names)), *map(line, rows), "",
            "Every step of each training, with the learning rate, the error and the numbers of the messages used, is in `<messages>_<seed>_steps.csv`, in this folder.", "", "## Made with", ""]
    if len(recipes) > 1:
        text += [f"**Careful: the trainings were not all made with the same versions or code ({len(recipes)} recipes).**", ""]
    for x in recipes.values():
        text += ["```json", json.dumps(x, indent=1), "```", ""]
    (TRAINED / "record.md").write_text("\n".join(text), encoding="utf-8")


def save_push(n, seed, name):
    pushes = explain(name)
    pushes.round(4).to_csv(FOLDER / f"{n}_{seed}_push.csv", index=False)
    return {k: round(float(v), 3) for k, v in averages(pushes).items()}


def scored():
    """The finished results in the folder. Stops if they belong to other sentences."""
    runs, now = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(FOLDER.glob("*_*.json"))], fingerprint()
    if any(r.get("sentences", now) != now for r in runs):  # the rehearsal was made before this check existed
        raise SystemExit(f"the sentences changed after they were scored, and the plan does not allow it. If it was a mistake in the table, move {FOLDER.relative_to(ROOT)} away, score everything again and say so in the report")
    return {(r["messages"], r["seed"]): r for r in runs}


def save(name, r):
    """In one move, so that a stop in the middle cannot leave half a file."""
    part = FOLDER / f"{name}.tmp"
    part.write_text(json.dumps(r, indent=1), encoding="utf-8")
    part.replace(FOLDER / f"{name}.json")


def score():
    """Measures the sentences with every kept filter. The League messages were measured when it was trained."""
    if all_problems():
        raise SystemExit("\n".join(all_problems()))
    done, now, failed = scored(), fingerprint(), []
    d, (_, val, test) = sentences(), data("current")
    parts, everything = {"validation": val, "test": test, **d}, [t for x in d.values() for t in x["text"]]
    table = pd.concat([pd.DataFrame({"part": k, "row": range(len(x))}) for k, x in d.items()], ignore_index=True)
    before = Filter("base").logit(everything)
    FOLDER.mkdir(parents=True, exist_ok=True)
    trained = sorted(TRAINED.glob("*_*.json"))

    def one(f):
        r = json.loads(f.read_text(encoding="utf-8"))
        league = pd.read_csv(f.with_suffix(".csv"))
        league = league.loc[league["part"].isin(["validation", "test"]), ["part", "row", "step_0", f"step_{STEPS}"]]
        t = pd.concat([league, table.assign(step_0=before, **{f"step_{STEPS}": Filter(f"own/kept/{f.stem}").logit(everything)})], ignore_index=True)
        r["looks"] = [measure(s, {k: t.loc[t["part"] == k, f"step_{s}"].to_numpy() for k in parts}, parts) for s in (0, STEPS)]
        t.round(4).to_csv(FOLDER / f"{f.stem}.csv", index=False)
        return {**r, "sentences": now}

    def weights(f):
        r = json.loads((FOLDER / f.name).read_text(encoding="utf-8"))
        return {**r, "push_after_the_last_step": save_push(r["messages"], r["seed"], f"own/kept/{f.stem}")}

    for what, work, ready in (("scores", one, set(done)), ("weights of the words", weights, {k for k, r in done.items() if "push_after_the_last_step" in r})):
        for f in trained:
            n, seed = map(int, f.stem.split("_"))
            if (n, seed) in ready or f.stem in failed:
                continue
            start = time.time()
            try:
                save(f.stem, work(f))
                print(what, n, seed, f"{time.time() - start:.0f}s", flush=True)
            except Exception as error:  # one damaged filter must not stop the others
                failed.append(f.stem)
                print("FAILED", what, n, seed, repr(error)[:200], flush=True)
        print(what, "done", flush=True)
    if failed:
        raise SystemExit(f"not measured: {failed}. Run \"score\" again first: it repeats only these. If it fails again, train them again with \"keep\", after moving their files away")


def repeat():
    """The first training of each size was also done in the rehearsal. The scores must be equal, up to rounding."""
    for other in sorted((OUT / "amount").glob("*_0.csv"), key=lambda f: int(f.stem.split("_")[0])):
        f = TRAINED / other.name
        if not f.exists():
            print(f.stem, "is not trained yet")
        else:
            a, b = (pd.read_csv(x).query("part in ('validation', 'test', 'insults')").set_index(["part", "row"]) for x in (f, other))
            gap = float((a - b[a.columns]).abs().to_numpy().max()) if len(a) == len(b) else np.inf
            print(f.stem, "largest difference", round(gap, 4), "the same" if round(gap, 4) <= 0.0005 else "DIFFERENT")


def drawn_again(n, draws=10000):
    """How often each of n groups is drawn when n groups are drawn with replacement, as shares."""
    return np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), size=draws) / n


def interval(values, sizes):
    """95% interval, and a wider one for claims about "at some size", which give the result several chances."""
    q = lambda miss: [round(float(np.quantile(values, x)), 3) for x in (miss / 2, 1 - miss / 2)]
    return {"interval_95": q(0.05), "interval_for_all_sizes": q(0.05 / sizes)}


def threat_change(tables, part, sizes, minus=None):
    """How much the last step moved the threat AUC, averaged over the trainings of one size. Whole groups are drawn again.
    With "minus", the change of that control is taken away first."""
    def before_after(part):
        """Row: group of the threat. Column: group of the game sentence. 1 if the threat scores higher, 0.5 if equal."""
        d = sentences()[part]
        at = {(a, m): d[(d["target"] == a) & (d["meaning"] == m)].sort_values("group").index for a in ("him", "you") for m in ("game", "real")}
        wins = lambda z: np.mean([np.sign(np.subtract.outer(z[at[a, "real"]], z[at[a, "game"]])) / 2 + 0.5 for a in ("him", "you")], axis=0)
        z = [t[t["part"] == part].reset_index(drop=True) for t in tables]
        return [(wins(t["step_0"].to_numpy()), wins(t[f"step_{STEPS}"].to_numpy())) for t in z]

    pair = before_after(part)
    gains = [b - a for a, b in pair]
    if minus:
        gains = [g - (b - a) for g, (a, b) in zip(gains, before_after(minus))]
    gain, times = np.mean(gains, axis=0), drawn_again(len(gains[0]))
    twin = {} if minus else {"own_twin_scores_lower_before_and_after": [round(float(np.mean([np.diag(p[k]).mean() for p in pair])), 3) for k in (0, 1)]}
    return {"change": round(float(gain.mean()), 3), "each_training": [round(float(g.mean()), 3) for g in gains], **twin, **interval(np.einsum("di,ij,dj->d", times, gain, times), sizes)}


def read_together(tables, sizes):
    """Does the filter read the words together, or only add them up? (the author's question, 28 December)

    "house" instead of "lane" raises the score by some amount. If the words are only added up, it is the same amount
    with "kill" and with "meet". The number is the first minus the second, in log-odds: above zero, "house" counts
    for more next to a violent verb. Whole groups are drawn again."""
    d = pairs()

    def lift(t, part, step):
        z = pd.Series(t.loc[t["part"] == part, step].to_numpy()).groupby([d["group"], d["target"], d["meaning"]]).mean().unstack("meaning")
        return (z["real"] - z["game"]).groupby("group").mean().to_numpy()

    extra = [np.mean([lift(t, SET, step) - lift(t, "harmless_verb", step) for t in tables], axis=0) for step in ("step_0", f"step_{STEPS}")]
    times = drawn_again(len(extra[0]))
    return {name: {"value": round(float(x.mean()), 3), **interval(times @ x, sizes)} for name, x in (("before", extra[0]), ("after", extra[1]), ("change", extra[1] - extra[0]))}


def flag_change(tables, val, sizes):
    """Share of the sentences that are flagged, before and after. Whole groups are drawn again. The 5% line is taken as known."""
    d, harmless, out = pairs(), (val["y"] == 0).to_numpy(), {}

    def share(t, step, name):
        line = 0 if name == "usual_line" else np.quantile(t.loc[t["part"] == "validation", step].to_numpy()[harmless], 1 - FALSE_ALARMS)
        return pd.Series(t.loc[t["part"] == SET, step].to_numpy() > line).groupby([d["meaning"], d["group"]]).mean()

    for name in ("usual_line", "5_percent"):
        a, b = (np.mean([share(t, step, name) for t in tables], axis=0) for step in ("step_0", f"step_{STEPS}"))
        meaning = share(tables[0], "step_0", name).index.get_level_values(0)
        for m in ("game", "real"):
            x, y = a[meaning == m], b[meaning == m]
            out[f"{name}_{m}"] = {"before": round(float(x.mean()), 3), "after": round(float(y.mean()), 3), "change": round(float((y - x).mean()), 3), **interval(drawn_again(len(x)) @ (y - x), sizes)}
    return out


def verb_change(before, after, sizes):
    """Share of its weight that the verb keeps, in real threats minus in game talk. Whole groups are drawn again."""
    d = pairs()
    by_group = lambda p, m: p.loc[p["part"] == SET, "word"].reset_index(drop=True)[d["meaning"] == m].groupby(d["group"]).mean().to_numpy()
    x, y = ({m: by_group(p, m) for m in ("game", "real")} for p in (before, after))
    times = drawn_again(len(x["game"]))
    kept = lambda w: (w @ y["real"]) / (w @ x["real"]) - (w @ y["game"]) / (w @ x["game"])
    return {"real_minus_game": round(float(kept(np.full(len(x["game"]), 1.0))), 3), **interval(kept(times), sizes)}


def league_change(tables, test, sizes, draws=1000):
    """The same for toxic League messages. Whole matches are drawn again."""
    z = [t[t["part"] == "test"] for t in tables]
    match, y = pd.factorize(test["chatlog_id"])[0], test["y"].to_numpy()
    gain = lambda w: np.mean([roc_auc_score(y, t[f"step_{STEPS}"], sample_weight=w) - roc_auc_score(y, t["step_0"], sample_weight=w) for t in z])
    times = drawn_again(match.max() + 1, draws)
    return {"change": round(float(gain(np.ones(len(y)))), 3), **interval([gain(w[match] + 1e-12) for w in times], sizes)}


def report():
    runs, first_push, (_, val, test) = list(scored().values()), explain("base"), data("current")
    before = averages(first_push)
    sizes, out = sorted({r["messages"] for r in runs}), []
    for n in sizes:
        mine = sorted((r for r in runs if r["messages"] == n), key=lambda r: r["seed"])
        tables = [pd.read_csv(FOLDER / f"{n}_{r['seed']}.csv") for r in mine]
        mean = lambda f: round(float(np.mean([f(r) for r in mine])), 3)
        steps = [x["step"] for x in mine[0]["looks"]]
        words = {}
        if all("push_after_the_last_step" in r for r in mine):  # "score" gives the weights later than the scores
            words = {"push_kept": {k: round(mean(lambda r: r["push_after_the_last_step"][k]) / before[k], 2) for k in before}}
            files = [FOLDER / f"{n}_{r['seed']}_push.csv" for r in mine]
            if all(f.exists() for f in files):  # the first runs of the rehearsal saved only the averages
                pushes = [pd.read_csv(f) for f in files]
                words["verb_push_kept"] = verb_change(first_push, pushes[0].assign(word=np.mean([p["word"] for p in pushes], axis=0)), len(sizes))
        extra = {"hidden_threats": {k: [mean(lambda r: r["looks"][i]["hidden_threats"][k]) for i in (0, -1)] for k in mine[0]["looks"][0]["hidden_threats"]}} if "hidden_threats" in mine[0]["looks"][0] else {}
        flagged = lambda i: {k: {m: mean(lambda r: r["looks"][i]["flagged"][k][m]) for m in ("game", "real")} for k in mine[0]["looks"][i]["flagged"]}
        out.append({"messages": n, "seeds": [r["seed"] for r in mine], "minutes": mean(lambda r: r["minutes"]), "messages_with_kill": [r["messages_with_kill"] for r in mine],
                    "auc_toxic_league_messages": mean(lambda r: r["looks"][-1]["auc_toxic_test_messages"]), "league_change": league_change(tables, test, len(sizes)),
                    "auc_threats": mean(lambda r: r["looks"][-1]["auc_threats"][SET]), "threat_change": threat_change(tables, SET, len(sizes)),
                    "controls": {k: threat_change(tables, k, len(sizes)) for k in ("harmless_verb", "differing_words") if (tables[0]["part"] == k).any()},
                    **({"threat_change_minus_harmless_verb": threat_change(tables, SET, len(sizes), minus="harmless_verb"), "read_together": read_together(tables, len(sizes))} if (tables[0]["part"] == "harmless_verb").any() else {}), **extra, "flag_change": flag_change(tables, val, len(sizes)),
                    "flagged_before": flagged(0), "flagged_after": flagged(-1), **words,
                    "auc_threats_by_step": {steps[i]: mean(lambda r: r["looks"][i]["auc_threats"][SET]) for i in range(len(steps))}, "validation_loss_by_step": {steps[i]: mean(lambda r: r["looks"][i]["validation_loss"]) for i in range(len(steps))}})
    first = runs[0]["looks"][0]
    res = {"sentences": SET, "sentences_of_each_kind": int((pairs()["meaning"] == "real").sum()), "before_training": {"auc_toxic_league_messages": first["auc_toxic_test_messages"], "auc_threats": first["auc_threats"][SET], "push": {k: round(float(v), 3) for k, v in before.items()}}, "sizes": out}
    FOLDER.with_suffix(".json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for x in out:
        print(json.dumps(x))
    print("trainings of each size:", {x["messages"]: len(x["seeds"]) for x in out}, "| without the weights of the words:", [x["messages"] for x in out if "push_kept" not in x])


if __name__ == "__main__":
    torch.set_num_threads(5)
    if sys.argv[1] == "report":
        report()
    elif sys.argv[1] == "check":
        print("\n".join(all_problems()) or f"no problems in {pairs()['group'].nunique()} pairs and {0 if hidden() is None else len(hidden()) // 2} hidden threats")
        print("\n".join(["to look at:"] + doubts()) if doubts() else "nothing to look at")
    elif sys.argv[1] == "score":
        score()
    elif sys.argv[1] in ("repeat", "record"):
        {"repeat": repeat, "record": record}[sys.argv[1]]()
    else:
        train(int(sys.argv[1]), int(sys.argv[2]))
