"""Pilot: after League training, does a violent verb get two meanings, or only a lower volume?

In the 20 practice groups the same verb is used in the game and in real life. If
League training teaches context, the verb's Shapley value should fall more in the
game sentences than in the real ones. If it falls the same, the filter only
became quieter about the word.

Usage: uv run python pilot/chat/quieter_or_wiser.py explain base|own/current_0|...
       uv run python pilot/chat/quieter_or_wiser.py report
Writes results/pilot/chat/quieter_or_wiser.json. The sentences are the AI
assistant's practice sentences, so this is a rehearsal and not evidence.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

import word_change as wc
from analyse import OUT, read
from explain import Filter

wc.EXACT_UP_TO = 8  # few sentences, so exact values are affordable
path = lambda name: OUT / f"verb_{name.replace('/', '_')}.csv"


def explain(name):
    torch.set_num_threads(4)
    d, flt, rng = read(Path(__file__).with_name("pairs_practice.csv")), Filter(name), np.random.default_rng(0)
    plans = [wc.plan(t.split(), rng) for t in d["text"]]
    texts = sorted({x for p in plans for x in p[2]})
    score = dict(zip(texts, flt.logit(texts, batch=256)))
    verb, rest = [], []
    for (o, s, xs), t, w in zip(plans, d["text"], d["word"]):
        words = t.split()
        phi = wc.values(len(words), o, s, score, xs)
        k = words.index(w)
        verb.append(phi[k]), rest.append(phi.sum() - phi[k])
    d.assign(verb=verb, rest=rest).to_csv(path(name), index=False)
    print(name, "texts", len(texts), flush=True)


def report():
    table = lambda n: read(path(n)).astype({"verb": float, "rest": float}).pivot_table(index="group", columns="meaning", values="verb")
    before, after = table("base"), [table(n) for n in wc.LEAGUE]
    league = sum(after) / len(after)
    rng, k = np.random.default_rng(0), len(before)
    pick = rng.integers(0, k, (10000, k))
    keeps = lambda x, i=slice(None): league[x].to_numpy()[i].mean(axis=-1) / before[x].to_numpy()[i].mean(axis=-1)
    gap = keeps("real", pick) - keeps("game", pick)
    res = {"groups": k, "trainings": len(after),
           "verb_value": {m: {"general": round(float(before[m].mean()), 2), "league": round(float(league[m].mean()), 2), "each_training": [round(float(a[m].mean()), 2) for a in after], "share_kept": round(float(keeps(m)), 3)} for m in ("game", "real")},
           "share_kept_real_minus_game": {"value": round(float(keeps("real") - keeps("game")), 3), "interval_95": [round(float(x), 3) for x in np.percentile(gap, [2.5, 97.5])],
                                          "each_training": [round(float(a["real"].mean() / before["real"].mean() - a["game"].mean() / before["game"].mean()), 3) for a in after]}}
    (OUT / "quieter_or_wiser.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    explain(sys.argv[2]) if sys.argv[1] == "explain" else report()
