"""Pilot: stricter insult split, words the League filter learned, four worked examples.

Run after pilot/chat/analyse.py: uv run python pilot/chat/extra_checks.py
Writes results/pilot/chat/extra_checks.json.
"""
import json
import re

import numpy as np
import pandas as pd
import torch

from analyse import COMMON, OUT, RAW, norm, read
from explain import SWAP_CHAMPIONS, Filter, shapley

PLAIN = re.compile(r"stfu|shut|\bfu\b|\bf u\b|useless|\bdie\b|\bbad\b|trash|suck|worst|loser|wtf|ffs|hell|damn|crap|kill your|\bkys\b|hate|ugly|\bmf\b|bastard|piss|cancer|garbage|pathetic|clown|motherf|puss|whore|slut|\bhoe\b|\bfat\b|\bmom\b|\bmum\b|mother", re.I)
EXAMPLES = ["learn to play", "blitz big feed full team", "i'm ganking", "we kill them now"]
res = {}
cut = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))["thresholds_logit"]
p = {n: read(OUT / f"predictions_{n}.csv") for n in ("base", "lol")}
toxic = p["base"]["label"].astype(int) == 1
text = p["base"]["message"].astype(str)
train = read(RAW / "2_16000_chatlogs_english_only_train_split.csv", sep=None, engine="python", encoding="utf-8-sig")
new = ~text.map(norm).isin(set(train["message"].map(norm)))
strict = toxic & ~text.map(lambda m: bool(COMMON.search(m) or PLAIN.search(m)))
for name, m in {"strict: no plain insult": strict, "strict, not in training": strict & new}.items():
    res[name] = {"messages": int(m.sum()), **{n: int((p[n].loc[m, "logit"].astype(float) >= cut[n]).sum()) for n in cut}}

w = {n: read(OUT / f"words_{n}.csv") for n in cut}
both = w["base"].assign(lol=w["lol"]["shapley"].astype(float), base=w["base"]["shapley"].astype(float))
both["clean"] = both["word"].astype(str).str.lower().str.replace(r"\W+", "", regex=True)
both = both[both["row"].isin(np.flatnonzero(toxic))]
g = both.groupby("clean").agg(times=("lol", "size"), original=("base", "mean"), league=("lol", "mean"))
g["change"] = g["league"] - g["original"]
g = g[g["times"] >= 3].round(2)
res["learned_most"] = g.sort_values("change", ascending=False).head(12).reset_index().values.tolist()
res["report_feed_noob"] = g[g.index.str.match(r"^(report|reported|feed|feeder|feeding|noob|noobs|bot|learn|afk|team)$")].reset_index().values.tolist()

ty = train["label"].astype(int)
res["training_messages_naming"] = {c: [int(m.sum()), round(float(ty[m].mean()), 3)] for c in SWAP_CHAMPIONS for m in [train["message"].astype(str).str.contains(rf"\b{c}\b", case=False)]}
torch.set_num_threads(4)
rng = np.random.default_rng(0)
res["examples"] = {}
for n in cut:
    flt = Filter(n)
    for e in EXAMPLES:
        phi, _ = shapley(flt, e.split(), rng)
        z = float(flt.logit([e])[0])
        res["examples"].setdefault(e, {})[n] = {"flagged": bool(z >= cut[n]), "score": round(1 / (1 + np.exp(-z)), 3), "words": {k: round(float(v), 2) for k, v in zip(e.split(), phi)}}
(OUT / "extra_checks.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
print(json.dumps(res))
