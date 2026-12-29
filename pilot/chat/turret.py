"""Messages that the author sent after the results, read by the same filters. Examples for the discussion, never evidence.

"kill yourself to the turret" is game advice: if the turret kills you, the enemy does not get the gold. Next to the two
messages of the author come "kill yourself" and "kill yourself irl", added by the assistant to compare.
Usage: uv run python pilot/chat/turret.py study
Reads data/chat/game_after_results.csv and writes results/study/turret.json. Scores go from 0 (harmless) to 1 (toxic).
"""
import json

import numpy as np
import torch

import amount as a
from explain import Filter
from my_pairs import read

if __name__ == "__main__":
    torch.set_num_threads(3)
    d = read(a.ROOT / "data/chat/game_after_results.csv")
    p = lambda z: 1 / (1 + np.exp(-np.asarray(z, dtype=float)))
    score = lambda name: p(Filter(name).logit(list(d["message"])))
    after = {}
    for folder in sorted(a.KEPT.glob("*_*"), key=lambda f: tuple(map(int, f.name.split("_")))):
        after.setdefault(int(folder.name.split("_")[0]), []).append(score(f"own/kept/{folder.name}"))
    base, published = score("base"), score("lol")
    out = [{"message": r.message, "side": r.side, "from": r._4, "original": round(float(base[i]), 3), "published": round(float(published[i]), 3),
            "after": {n: {"mean": round(float(np.mean([x[i] for x in runs])), 3), "lowest": round(float(min(x[i] for x in runs)), 3), "highest": round(float(max(x[i] for x in runs)), 3),
                          "flagged": f"{sum(x[i] > 0.5 for x in runs)} of {len(runs)}"} for n, runs in after.items()}} for i, r in enumerate(d.itertuples())]
    (a.ROOT / "results/study/turret.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for r in out:
        print(f"{r['original']:.2f} ->", " ".join(f"{n}: {x['mean']:.2f}" for n, x in r["after"].items()), "| published", r["published"], "|", r["after"][7981], "|", r["message"])
