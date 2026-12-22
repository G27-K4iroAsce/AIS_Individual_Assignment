"""Pilot: which words change meaning for the filter when it is trained on League chat?

The same messages, from matches the League filters did not train on, are explained
in the general filter and in our three League filters. A word's change is its
average Shapley value after League training minus before.

The filters use different scales. So each word also gets a place from 0 to 100
among the compared words, inside each filter. A word counts as "up" or "down"
only when its value and its place move the same way in all three trainings.
(A first version divided by the spread of the scores. A testing agent showed that
this can invent falls, because other words change the spread.)

EXPECTED is a practice list, written by the AI assistant before this script was
run, but after seeing the most toxic words of the published filter. In a real
study the author writes the list first, without seeing any score.

Usage: uv run python pilot/chat/word_change.py explain base|own/current_0|own/current_1|own/current_2
       uv run python pilot/chat/word_change.py report
The explained messages stay out of git. The report goes to results/pilot/chat/word_change.json.
"""
import itertools
import json
import math
import re
import sys

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

from analyse import OUT, read
from explain import Filter
from retrain import data

LEAGUE = ["own/current_0", "own/current_1", "own/current_2"]
MIN_MESSAGES = 5
EXACT_UP_TO, ORDERINGS = 5, 8  # fewer than in explain.py: here only averages over many messages count
EXPECTED = {
    "falls (violent in life, normal in the game)": ["kill", "kills", "killed", "killing", "die", "died", "dies", "dead", "death", "shoot", "destroy", "fight", "attack", "gank", "bait", "burn"],
    "rises (an insult or a complaint only in the game)": ["feed", "feeder", "feeding", "fed", "feeds", "int", "inting", "afk", "report", "reported", "noob", "noobs", "bronze", "boosted", "bot", "bots", "trash", "uninstall", "learn", "useless", "troll", "trolling", "ks"],
    "stays (the same in both)": ["fuck", "fucking", "shit", "idiot", "idiots", "stupid", "stfu", "bitch", "retard", "ass", "moron", "hi", "hello", "thanks", "ty", "ok", "yes", "good", "nice", "sorry"],
}
clean = lambda w: re.sub(r"[^a-z0-9]+", "", str(w).lower())
path = lambda name: OUT / f"wordchange_{name.replace('/', '_')}.csv"


def held_out():
    fit, val, test = data("current")
    return fit, pd.concat([val, test]).reset_index(drop=True)


def plan(words, rng):
    """All the masked versions of one message that its Shapley values need."""
    n = len(words)
    text = lambda keep: " ".join(w if k else "[MASK]" for w, k in zip(words, keep))
    if n <= EXACT_UP_TO:
        sets = list(itertools.product([0, 1], repeat=n))
        return None, sets, [text(s) for s in sets]
    orders = [rng.permutation(n) for _ in range(ORDERINGS // 2)]
    orders += [o[::-1] for o in orders]
    texts = []
    for o in orders:
        keep = [0] * n
        texts.append(text(keep))
        for i in o:
            keep[i] = 1
            texts.append(text(keep))
    return orders, None, texts


def values(n, orders, sets, score, texts):
    phi = np.zeros(n)
    if orders is None:
        v = dict(zip(sets, (score[x] for x in texts)))
        for s in sets:
            weight = math.factorial(sum(s)) * math.factorial(n - sum(s) - 1) / math.factorial(n) if sum(s) < n else 0
            for i in range(n):
                if not s[i]:
                    phi[i] += weight * (v[s[:i] + (1,) + s[i + 1:]] - v[s])
        return phi
    v = np.array([score[x] for x in texts]).reshape(len(orders), n + 1)
    for o, row in zip(orders, v):
        phi[o] += np.diff(row)
    return phi / len(orders)


def explain(name):
    """Same values as shapley() in explain.py, but all messages are scored together, which is much faster."""
    torch.set_num_threads(4)
    _, d = held_out()
    flt, rng = Filter(name), np.random.default_rng(0)
    plans = {t: plan(t.split()[:40], rng) for t in d["text"].unique() if t.split()}
    texts = sorted({x for _, _, xs in plans.values() for x in xs} | set(d["text"]))
    score = dict(zip(texts, flt.logit(texts, batch=256)))
    value = {t: values(len(t.split()[:40]), o, s, score, xs) for t, (o, s, xs) in plans.items()}
    gap = max(abs(value[t].sum() - (score[xs[-1]] - score[xs[0]])) for t, (_, _, xs) in plans.items())
    rows = [(i, k, clean(w), p, score[t]) for i, t in enumerate(d["text"]) if t in value for k, (w, p) in enumerate(zip(t.split()[:40], value[t]))]
    pd.DataFrame(rows, columns=["row", "position", "word", "shapley", "logit"]).to_csv(path(name), index=False)
    print(name, "messages", len(d), "texts scored", len(texts), "largest gap", round(gap, 6), flush=True)


def report():
    fit, d = held_out()
    value = {}
    for n in ["base"] + LEAGUE:
        w = read(path(n))
        w["shapley"] = w["shapley"].astype(float)
        w = w[w["word"] != ""]
        value[n] = w.groupby("word")["shapley"].mean()
        counts = w.groupby("word")["row"].nunique()
    t = pd.DataFrame(value)
    t["messages"] = counts
    t = t[t["messages"] >= MIN_MESSAGES].copy()
    place = t[["base"] + LEAGUE].rank(pct=True) * 100
    raw, moved = t[LEAGUE].sub(t["base"], axis=0), place[LEAGUE].sub(place["base"], axis=0)
    t["league"], t["change"], t["moved"] = t[LEAGUE].mean(axis=1), raw.mean(axis=1), moved.mean(axis=1)
    both = pd.concat([raw, moved], axis=1)
    t["direction"] = np.where((both > 0).all(axis=1), "up", np.where((both < 0).all(axis=1), "down", "unclear"))

    # The simple rival, without explanations: how much more often is a word used in toxic training messages?
    toxic, harmless = fit[fit["y"] == 1], fit[fit["y"] == 0]
    have = lambda part: part["text"].map(lambda s: {clean(x) for x in s.split()}).explode().value_counts()
    t["in_toxic"], t["in_harmless"] = have(toxic).reindex(t.index).fillna(0), have(harmless).reindex(t.index).fillna(0)
    t["count_score"] = np.log((t["in_toxic"] + 0.5) / (len(toxic) + 1)) - np.log((t["in_harmless"] + 0.5) / (len(harmless) + 1))
    seen = t[t["in_toxic"] + t["in_harmless"] >= 5]

    rho = lambda x, y: round(float(spearmanr(x, y)[0]), 2)
    line = lambda r: {"word": r.name, "messages": int(r["messages"]), "general": round(r["base"], 1), "league": round(r["league"], 1), "places_moved": round(r["moved"]),
                      "direction": r["direction"], "training_messages_toxic_harmless": [int(r["in_toxic"]), int(r["in_harmless"])]}
    res = {"messages": len(d), "toxic": int(d["y"].sum()), "words_compared": len(t), "directions": t["direction"].value_counts().to_dict(),
           "agreement_between_trainings": [rho(moved[x], moved[y]) for x, y in ((LEAGUE[0], LEAGUE[1]), (LEAGUE[0], LEAGUE[2]), (LEAGUE[1], LEAGUE[2]))],
           "agreement_with_word_counting": {"words": len(seen), "league": rho(seen["league"], seen["count_score"]), "general": rho(seen["base"], seen["count_score"]), "places_moved": rho(seen["moved"], seen["count_score"])},
           "agreement_of_places_moved_with_value_before": rho(t["moved"], t["base"]),
           "rose_most": [line(r) for _, r in t[t["direction"] == "up"].sort_values("change").tail(15).iloc[::-1].iterrows()],
           "fell_most": [line(r) for _, r in t[t["direction"] == "down"].sort_values("change").head(15).iterrows()], "practice_list": {}}
    for k, words in EXPECTED.items():
        g = t.reindex(words).dropna(subset=["change"])
        res["practice_list"][k] = {"words_found": len(g), **{x: int((g["direction"] == x).sum()) for x in ("up", "down", "unclear")}, "words": [line(r) for _, r in g.iterrows()]}
    (OUT / "word_change.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("rose_most", "fell_most", "practice_list")}, indent=1))
    show = lambda rows: "\n".join(f"  {r['word']:12s} n={r['messages']:<4d} general {r['general']:+.1f} league {r['league']:+.1f} places {r['places_moved']:+d} {r['direction']:8s} training {r['training_messages_toxic_harmless']}" for r in rows)
    print("ROSE\n" + show(res["rose_most"])); print("FELL\n" + show(res["fell_most"]))
    for k, g in res["practice_list"].items():
        print(k, {x: y for x, y in g.items() if x != "words"}); print(show(g["words"]))


if __name__ == "__main__":
    explain(sys.argv[2]) if sys.argv[1] == "explain" else report()
