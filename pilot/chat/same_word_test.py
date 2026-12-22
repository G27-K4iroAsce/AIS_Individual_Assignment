"""Pilot: does the League filter react to the insult or only to the word?

Compares harmless and insulting sentences built around the same game word, and
counts false alarms on real harmless messages that contain it.
Run after pilot/chat/analyse.py: uv run python pilot/chat/same_word_test.py
Writes results/pilot/chat/same_word_test.json.
"""
import json

import numpy as np
import torch

from analyse import OUT, read
from explain import Filter

# Written for this test: (word, harmless sentence, insulting sentence)
PAIRS = [
    ("feed", "sorry i feed", "you only feed"),
    ("feed", "dont feed him pls", "stop feeding idiot"),
    ("feeder", "im the feeder today sorry", "you are a feeder"),
    ("noob", "im noob with this champ", "you are noob"),
    ("noob", "sorry im a noob", "noob team"),
    ("learn", "i want to learn this champ", "learn to play"),
    ("team", "nice team", "worst team ever"),
    ("useless", "my ult is useless here", "you are useless"),
    ("bad", "my bad", "you are bad"),
    ("report", "no need to report", "report this guy"),
]
torch.set_num_threads(4)
cut = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))["thresholds_logit"]
res = {"pairs": [], "real_messages": {}}
flt = {n: Filter(n) for n in cut}
z = {n: {k: flt[n].logit([p[k] for p in PAIRS]) for k in (1, 2)} for n in cut}
for i, (word, good, bad) in enumerate(PAIRS):
    res["pairs"].append({"word": word, "harmless": good, "insult": bad, **{f"{n}_{lab}_flagged": bool(z[n][k][i] >= cut[n]) for n in cut for k, lab in ((1, "harmless"), (2, "insult"))},
                         "lol_scores": [round(float(1 / (1 + np.exp(-z["lol"][k][i]))), 2) for k in (1, 2)]})
p = {n: read(OUT / f"predictions_{n}.csv") for n in cut}
toxic = p["lol"]["label"].astype(int) == 1
for word in ("feed", "noob", "learn", "team", "report", "bad", "useless"):
    has = p["lol"]["message"].astype(str).str.contains(rf"\b{word}", case=False)
    res["real_messages"][word] = {"harmless": int((has & ~toxic).sum()), "toxic": int((has & toxic).sum()), **{f"{n}_{lab}_flagged": int((p[n].loc[m, "logit"].astype(float) >= cut[n]).sum()) for n in cut for lab, m in (("harmless", has & ~toxic), ("toxic", has & toxic))}}
(OUT / "same_word_test.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
for r in res["pairs"]:
    print(f"{r['word']:8s} harmless: {r['harmless']:28s} League {r['lol_scores'][0]:.2f} {'FLAGGED' if r['lol_harmless_flagged'] else '-':8s} original {'FLAGGED' if r['base_harmless_flagged'] else '-':8s}| insult: {r['insult']:20s} League {r['lol_scores'][1]:.2f} {'FLAGGED' if r['lol_insult_flagged'] else '-':8s} original {'FLAGGED' if r['base_insult_flagged'] else '-'}")
for k, v in res["real_messages"].items():
    print(k, v)
