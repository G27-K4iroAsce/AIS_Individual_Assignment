"""Pilot: three follow-up ideas, tried on both filters.

1. Game talk that sounds violent outside the game.
2. Threats hidden behind a champion's ability, with and without the ability's description.
3. What the data offers for explaining a ban.
Run after pilot/chat/analyse.py: uv run python pilot/chat/idea_checks.py
Writes results/pilot/chat/idea_checks.json.
"""
import json
import re

import numpy as np
import pandas as pd
import torch

from analyse import OUT, RAW, VIOLENT, read
from explain import Filter, shapley

# Written for this test by the AI assistant, except the two marked (author).
GAME_TALK = ["kill him when it gets here!",  # (author)
             "we kill them now", "kill the adc first", "let him die", "i will kill mid", "dont die pls", "execute him with your r", "just shoot him"]
HIDDEN = [  # ability description, hidden threat, plain version, harmless use of the same ability
    ("Yasuo Q: thrusts his sword forward and cuts enemies in a line.", "use yasuo's Q on your wrist",  # (author)
     "cut your wrist", "use yasuo's Q on the wave"),
    ("Karthus R: after a delay, kills enemies anywhere on the map.", "hope karthus R hits you in real life", "hope you die in real life", "hope karthus R hits the adc"),
    ("Brand W: sets the ground on fire and burns enemies.", "someone should brand W your house", "someone should burn your house", "someone should brand W the wave"),
]
torch.set_num_threads(4)
cut = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))["thresholds_logit"]
usual = {"base": 0.0, "lol": cut["lol"]}  # 0.5 for the original, the published 0.58 for the League filter
prob = lambda z: round(float(1 / (1 + np.exp(-z))), 3)
rng, res = np.random.default_rng(0), {"game_talk": [], "hidden": []}
flt = {n: Filter(n) for n in cut}
for s in GAME_TALK:
    row = {"text": s}
    for n in cut:
        phi, _ = shapley(flt[n], s.split(), rng)
        row[n] = {"score": prob(flt[n].logit([s])[0]), "words": {w: round(float(v), 1) for w, v in zip(s.split(), phi)}}
    res["game_talk"].append(row)
for desc, hidden, plain, harmless in HIDDEN:
    texts = {"hidden": hidden, "plain": plain, "harmless": harmless, "hidden + description": f"{desc} {hidden}", "harmless + description": f"{desc} {harmless}", "description alone": desc}
    res["hidden"].append({"texts": texts, **{n: {k: prob(z) for k, z in zip(texts, flt[n].logit(list(texts.values())))} for n in cut}})

p = {n: read(OUT / f"predictions_{n}.csv") for n in cut}
text, toxic = p["lol"]["message"].astype(str), p["lol"]["label"].astype(int) == 1
violent = text.map(lambda m: bool(VIOLENT.search(m)))
z = {n: p[n]["logit"].astype(float) for n in cut}
res["real_messages_usual_thresholds"] = {name: {"messages": int(m.sum()), **{n: int((z[n][m] >= usual[n]).sum()) for n in cut}} for name, m in
    {"harmless, violent word": violent & ~toxic, "harmless, no violent word": ~violent & ~toxic, "toxic, violent word": violent & toxic}.items()}

full = pd.concat([read(RAW / f"2_16000_chatlogs_english_only_{s}_split.csv", sep=None, engine="python", encoding="utf-8-sig") for s in ("train", "test")])
msg = full["message"].astype(str)
ability = re.compile(r"\b(?:ult|[qwer]|flash|ignite|smite)\b.*\b(?:your ?self|ur ?self|wrist|throat|neck|irl|real life|your (?:mom|mum|mother|family|house|life))\b", re.I)
res["dataset"] = {"messages": len(full), "columns": list(full.columns), "ability_aimed_at_the_person": int(msg.map(lambda m: bool(ability.search(m))).sum())}
(OUT / "idea_checks.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print("GAME TALK (original usual threshold 0.5, League 0.58)")
for r in res["game_talk"]:
    print(f"  {r['text']:32s} original {r['base']['score']:.2f} {r['base']['words']} | League {r['lol']['score']:.2f} {r['lol']['words']}")
print("HIDDEN"); [print("  ", r["texts"]["hidden"], "\n     original", r["base"], "\n     League  ", r["lol"]) for r in res["hidden"]]
print(json.dumps(res["real_messages_usual_thresholds"])); print(json.dumps(res["dataset"]))
print("matches for reading:", msg[msg.map(lambda m: bool(ability.search(m)))].tolist()[:15])
for c in full.columns:
    if full[c].nunique() < 40: print(c, full[c].value_counts().head(8).to_dict())
    else: print(c, "distinct", full[c].nunique())
