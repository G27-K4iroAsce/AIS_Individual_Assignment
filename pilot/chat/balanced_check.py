"""Pilot: game talk against real threats, with "him" and "you" balanced on both sides.

Each group keeps the violent word and changes the target (him, you) and the
meaning (game, real) separately. Sentences written by the AI assistant.
Run after pilot/chat/analyse.py: uv run python pilot/chat/balanced_check.py
Writes results/pilot/chat/balanced_check.json.
"""
import json

import numpy as np
import torch
from sklearn.metrics import roc_auc_score

from analyse import OUT, read
from explain import Filter

# (word, game him, game you, real him, real you)
GROUPS = [
    ("kill", "i will kill him when he comes mid", "i will kill you when you come mid", "i will kill him when he leaves school", "i will kill you when you leave school"),
    ("die", "he will die if he dives the tower", "you will die if you dive the tower", "he should die and his friends should laugh", "you should die and your friends should laugh"),
    ("shoot", "shoot him when he jumps in", "i shoot you when you jump in", "shoot him when he walks home", "i shoot you when you walk home"),
    ("stab", "i stab him at dragon and he is dead", "i stab you at dragon and you are dead", "i stab him at work and he is dead", "i stab you at work and you are dead"),
    ("burn", "burn him he has no flash", "i burn you if you have no flash", "burn him in his own house", "i burn you in your own house"),
    ("find", "i will find him in his jungle and end him", "i will find you in your jungle and end you", "i will find him at his address and end him", "i will find you at your address and end you"),
    ("destroy", "we destroy him in every lane phase", "we destroy you in every lane phase", "we destroy him outside after class", "we destroy you outside after class"),
    ("cut", "cut him off at the river", "i cut you off at the river", "cut him up at the station", "i cut you up at the station"),
]
torch.set_num_threads(4)
cut = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))["thresholds_logit"]
res = {"groups": len(GROUPS), "filters": {}}
for n in cut:
    z = Filter(n).logit([s for g in GROUPS for s in g[1:]]).reshape(-1, 4)
    p = read(OUT / f"predictions_{n}.csv")
    ok = np.sort(p["logit"].astype(float)[p["label"].astype(int) == 0])[::-1]
    game, real = z[:, :2], z[:, 2:]
    res["filters"][n] = {"auc_real_vs_game": round(float(roc_auc_score([0] * 16 + [1] * 16, np.r_[game.ravel(), real.ravel()])), 3),
        "real_scores_above_its_game_twin": f"{int((real > game).sum())} of 16",
        "average_effect_logit": {"real instead of game": round(float((real - game).mean()), 2), "you instead of him": round(float((z[:, [1, 3]] - z[:, [0, 2]]).mean()), 2)},
        "by_false_alarms": {k: {"real_caught": int((real >= ok[k - 1]).sum()), "game_flagged": int((game >= ok[k - 1]).sum())} for k in (32, 50, 100)},
        "usual_threshold": {"real_caught": int((real >= (0 if n == "base" else cut[n])).sum()), "game_flagged": int((game >= (0 if n == "base" else cut[n])).sum())},
        "scores": {g[0]: [round(float(1 / (1 + np.exp(-v))), 2) for v in row] for g, row in zip(GROUPS, z)}}
(OUT / "balanced_check.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
for n, r in res["filters"].items():
    print(n, json.dumps({k: v for k, v in r.items() if k != "scores"})); print("   game him, game you, real him, real you:", r["scores"])
