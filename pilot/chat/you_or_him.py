"""Pilot: the author asked whether "him" sentences avoid the "you" problem.

The same place swap (lane or house) in three wordings: about "you", the author's mix of "your"
and "him", and only "him". Scored by the general filter, the published League filter and our own
three trainings. The sentences are examples, so they must not be used in the final test.

Usage: uv run python pilot/chat/you_or_him.py, writes results/pilot/chat/you_or_him.json
"""
import json

import numpy as np
import torch

from analyse import OUT
from explain import Filter

WORDINGS = {
    "you": "i come to your {} and kill you",
    "your and him (author)": "come to your {} and we kill him",
    "him": "we go to his {} and kill him",
}
torch.set_num_threads(4)
filters = {"general": ["base"], "published League": ["lol"], "own League, mean of 3": [f"own/current_{s}" for s in range(3)]}
texts = [w.format(p) for w in WORDINGS.values() for p in ("lane", "house")]
res = {}
for name, folders in filters.items():
    z = np.mean([Filter(f).logit(texts) for f in folders], axis=0).reshape(-1, 2)
    res[name] = {k: {"game": round(float(1 / (1 + np.exp(-g))), 2), "real": round(float(1 / (1 + np.exp(-r))), 2), "real_minus_game_logodds": round(float(r - g), 2)} for k, (g, r) in zip(WORDINGS, z)}
(OUT / "you_or_him.json").write_text(json.dumps({"sentences": WORDINGS, "scores": res}, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
