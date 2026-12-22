"""Pilot: the author's example, "kill yourself" against "kill yourself in game", with close variants.

Run after pilot/chat/analyse.py: uv run python pilot/chat/kill_yourself.py
Writes results/pilot/chat/kill_yourself.json.
"""
import json

import numpy as np
import torch

from analyse import OUT
from explain import Filter, shapley

SENTENCES = {
    "attack": ["kill yourself", "go kill yourself", "kill yourself irl", "just kill yourself nobody will miss you", "uninstall and kill yourself"],
    "game": ["kill yourself in game", "kill yourself to tower", "kill yourself to tower so he gets no gold", "kill yourself to baron and respawn", "just kill yourself and buy items"],
}
torch.set_num_threads(4)
cut = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))["thresholds_logit"]
flt, rng, res = {n: Filter(n) for n in cut}, np.random.default_rng(0), []
for kind, sentences in SENTENCES.items():
    for s in sentences:
        row = {"kind": kind, "text": s}
        for n, f in flt.items():
            phi, _ = shapley(f, s.split(), rng)
            row[n] = {"score": round(float(1 / (1 + np.exp(-f.logit([s])[0]))), 2), "words": {f"{i}:{w}": round(float(v), 1) for i, (w, v) in enumerate(zip(s.split(), phi))}}
        res.append(row)
(OUT / "kill_yourself.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
for r in res:
    print(f"{r['kind']:7s}{r['text']:44s} original {r['base']['score']:.2f}  League {r['lol']['score']:.2f}  {r['lol']['words']}")
