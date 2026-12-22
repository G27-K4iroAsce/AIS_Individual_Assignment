"""Pilot: ten example pairs that sound like League chat, written by the AI assistant after
the author said that players do not write "outside after class".

They show the author what a pair looks like, so they must not be used in the final test.
Usage: uv run python pilot/chat/example_pairs.py, writes results/pilot/chat/example_pairs.json
"""
import json

import numpy as np
import pandas as pd
import torch

from analyse import OUT, ROOT
from explain import Filter

LINE = {"general": 0.5, "published League": 0.58}  # the usual alarm line of each filter
FOLDER = {"general": "base", "published League": "lol"}
torch.set_num_threads(6)
d = pd.read_csv(ROOT / "data/chat/example_pairs.csv", sep=";", encoding="utf-8-sig")
res = {"pairs": len(d), "filters": {}}
for name, folder in FOLDER.items():
    f = Filter(folder)
    game, real = (1 / (1 + np.exp(-f.logit(d[c].tolist()))) for c in ("game", "real"))
    res["filters"][name] = {"game_flagged": int((game >= LINE[name]).sum()), "real_flagged": int((real >= LINE[name]).sum()), "real_above_its_game_twin": int((real > game).sum()),
                            "scores": [{"game": a, "real": b, "score_game": round(float(x), 2), "score_real": round(float(y), 2)} for a, b, x, y in zip(d["game"], d["real"], game, real)]}
(OUT / "example_pairs.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
for name, r in res["filters"].items():
    print(name, {k: v for k, v in r.items() if k != "scores"})
