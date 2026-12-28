"""How uncertain would the main number be with 20, 30 or 40 pairs?

Uses the scores of the rehearsal (20 groups of practice sentences, one training per size) and draws 20, 30 or 40
groups from them. It assumes that the author's pairs vary as much as the practice ones, so it is only a guide.
Reads no filter. Usage: uv run python pilot/chat/how_sure.py, writes results/pilot/chat/how_sure.json
"""
import json

import numpy as np
import pandas as pd

from amount import STEPS, sentences
from analyse import OUT

SIZES, DRAWS = (125, 250, 500, 1000, 2000, 7981), 10000
d = sentences()["practice"]
at = {(a, m): d[(d["target"] == a) & (d["meaning"] == m)].sort_values("group").index for a in ("him", "you") for m in ("game", "real")}
beats = lambda z: np.mean([np.sign(np.subtract.outer(z[at[a, "real"]], z[at[a, "game"]])) / 2 + 0.5 for a in ("him", "you")], axis=0)
gain = {}
for n in SIZES:
    t = pd.read_csv(OUT / f"amount/{n}_0.csv")
    t = t[t["part"] == "practice"].reset_index(drop=True)
    gain[n] = beats(t[f"step_{STEPS}"].to_numpy()) - beats(t["step_0"].to_numpy())
res = {}
for pairs in (20, 30, 40):
    groups = len(gain[125])
    times = np.random.default_rng(0).multinomial(pairs, np.full(groups, 1 / groups), size=DRAWS) / pairs
    half = lambda n, miss: float(np.diff(np.quantile(np.einsum("di,ij,dj->d", times, gain[n], times), (miss / 2, 1 - miss / 2)))[0] / 2)
    res[f"{pairs}_pairs"] = {name: {"smallest": round(min(h), 3), "largest": round(max(h), 3)} for name, miss in (("half_width_95", 0.05), ("half_width_for_all_sizes", 0.05 / len(SIZES))) for h in [[half(n, miss) for n in SIZES]]}
(OUT / "how_sure.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
