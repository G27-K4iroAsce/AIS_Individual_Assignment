"""Pilot: uncertainty of the main differences, and how game words are labelled.

Run after the other pilot scripts: uv run python pilot/chat/robustness.py
Writes results/pilot/chat/robustness.json.
"""
import json
import re

import numpy as np
import pandas as pd
from scipy.stats import chi2

from analyse import COMMON, GAMER, OUT, RAW, norm, read

rng = np.random.default_rng(0)
cut = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))["thresholds_logit"]
p = {n: read(OUT / f"predictions_{n}.csv") for n in cut}
text = p["lol"]["message"].astype(str)
toxic = p["lol"]["label"].astype(int) == 1
res = {}

# Change in the share of the decision on insult words, message by message.
share = {}
for n in cut:
    w = read(OUT / f"words_{n}.csv")
    w["up"] = w["shapley"].astype(float).clip(lower=0)
    word = w["word"].astype(str)
    w["insult"] = word.map(lambda x: bool(COMMON.search(x) or GAMER.match(re.sub(r"\W+", "", x))))
    share[n] = (w["up"] * w["insult"]).groupby(w["row"]).sum() / w["up"].groupby(w["row"]).sum().replace(0, np.nan)
common = text.map(lambda m: bool(COMMON.search(m)))
res["share_change_league_minus_original"] = {}
for name, m in {"common insult": toxic & common, "no common insult": toxic & ~common}.items():
    d = (share["lol"] - share["base"]).reindex(np.flatnonzero(m)).dropna().to_numpy()
    boot = rng.choice(d, (5000, len(d))).mean(axis=1)
    res["share_change_league_minus_original"][name] = {"messages": len(d), "mean": round(float(d.mean()), 3), "ci95": [round(float(x), 3) for x in np.percentile(boot, [2.5, 97.5])]}

# All eight champions together (Cochran's Q), instead of the most extreme pair.
res["champion_test"] = {}
for n in cut:
    s = read(OUT / f"swaps_{n}.csv")
    f = (s["logit"].astype(float) >= cut[n]).astype(int).groupby([s["row"], s["champion"]]).first().unstack()
    k, col, row = f.shape[1], f.sum(), f.sum(axis=1)
    q = (k - 1) * (k * (col**2).sum() - col.sum() ** 2) / (k * row.sum() - (row**2).sum())
    res["champion_test"][n] = {"q": round(float(q), 2), "p_value": float(chi2.sf(q, k - 1)), "decisions_that_change": int(row.between(1, k - 1).sum()), "messages": len(f)}

train = read(RAW / "2_16000_chatlogs_english_only_train_split.csv", sep=None, engine="python", encoding="utf-8-sig")
tt, ty = train["message"].astype(str), train["label"].astype(int)
res["training_labels"] = {}
for w in ("noob", "useless", "feed", "report", "learn", "bad"):
    m = tt.str.contains(rf"\b{w}", case=False)
    res["training_labels"][w] = {"messages": int(m.sum()), "toxic": int(ty[m].sum())}
# The same text labelled both toxic and harmless, over the training and test parts.
every = pd.DataFrame({"text": pd.concat([tt, text]).map(norm), "y": pd.concat([ty, toxic.astype(int)])})
g = every.groupby("text")["y"].agg(["size", "sum"])
g = g[g["size"] > 1]
both = g[(g["sum"] > 0) & (g["sum"] < g["size"])]
res["contradicting_labels"] = {"texts_repeated": len(g), "with_both_labels": len(both), "repeated_texts_ever_toxic": int((g["sum"] > 0).sum()), "messages_involved": int(both["size"].sum())}
(OUT / "robustness.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
for k, v in res.items():
    print(k, json.dumps(v))
print("\nnot saved, for reading only")
m = tt.str.contains(r"\bnoob", case=False)
print("harmless noob in training:", tt[m & (ty == 0)].tolist()[:12])
print("self-directed noob in training:", [(t, int(y)) for t, y in zip(tt[m], ty[m]) if re.search(r"\b(im|i'm|i am|me|my)\b", t, re.I)][:12])
fl = p["lol"]["logit"].astype(float) >= cut["lol"]
print("harmless but flagged:", text[fl & ~toxic].tolist())
print(both.sort_values("size", ascending=False).head(12))
