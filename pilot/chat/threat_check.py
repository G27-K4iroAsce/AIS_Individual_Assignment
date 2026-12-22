"""Pilot: does League training make the filter ignore real threats as well as game talk?

Run after pilot/chat/analyse.py: uv run python pilot/chat/threat_check.py
Writes results/pilot/chat/threat_check.json.
"""
import json
import re

import numpy as np
import torch
from sklearn.metrics import roc_auc_score

from analyse import OUT, RAW, VIOLENT, read
from explain import Filter

# Pairs written for this test by the AI assistant: same violent word, in the game and about the person.
PAIRS = [("kill him when he gets here", "i will find you and kill you"), ("kill the adc first", "someone should kill you"),
         ("dont die pls", "hope you die irl"), ("let him die", "hope your family dies"), ("we are all dead", "i want you dead irl"),
         ("just shoot him", "i will shoot you at school"), ("destroy the turret", "i will destroy your face irl"), ("i can stab him with e", "i will stab you irl"),
         ("he will die in one hit", "you should die of cancer"), ("kill yourself on tower so he gets no gold", "kill yourself"),
         ("their mid is dead", "your mom is dead"), ("die for baron its worth", "just die already you waste of life")]
torch.set_num_threads(4)
cut = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))["thresholds_logit"]
cuts = {"original, usual threshold": ("base", 0.0), "original, same false alarms as League": ("base", cut["base"]), "League, published threshold": ("lol", cut["lol"])}
flt = {n: Filter(n) for n in cut}
z = {n: [flt[n].logit([p[k] for p in PAIRS]) for k in (0, 1)] for n in cut}
prob = lambda v: round(float(1 / (1 + np.exp(-v))), 2)
res = {"pairs": [{"game": g, "threat": t, **{n: [prob(z[n][0][i]), prob(z[n][1][i])] for n in cut}} for i, (g, t) in enumerate(PAIRS)],
       "flagged": {k: {"game_talk": int((z[n][0] >= c).sum()), "real_threats": int((z[n][1] >= c).sum()), "of": len(PAIRS)} for k, (n, c) in cuts.items()}}
p = {n: read(OUT / f"predictions_{n}.csv") for n in cut}
text, toxic = p["lol"]["message"].astype(str), p["lol"]["label"].astype(int) == 1
m = text.map(lambda s: bool(VIOLENT.search(s)))
res["real_test_messages"] = {lab: {"messages": int(k.sum()), **{name: int((p[n]["logit"].astype(float)[k] >= c).sum()) for name, (n, c) in cuts.items()}} for lab, k in {"violent word, harmless": m & ~toxic, "violent word, toxic": m & toxic}.items()}
train = read(RAW / "2_16000_chatlogs_english_only_train_split.csv", sep=None, engine="python", encoding="utf-8-sig")
v = train["message"].astype(str).map(lambda s: bool(VIOLENT.search(s)))
res["training"] = {"violent_word_messages": int(v.sum()), "labelled_toxic": int(train["label"].astype(int)[v].sum())}
both = np.concatenate
res["ranking_auc"] = {n: round(float(roc_auc_score([0] * len(PAIRS) + [1] * len(PAIRS), both(z[n]))), 3) for n in cut}
# Same number of false alarms on the harmless test messages, at three levels.
harmless = {n: np.sort(p[n]["logit"].astype(float)[~toxic])[::-1] for n in cut}
res["matched_false_alarms"] = {k: {n: {"threats_caught": int((z[n][1] >= harmless[n][k - 1]).sum()), "game_talk_flagged": int((z[n][0] >= harmless[n][k - 1]).sum())} for n in cut} for k in (32, 50, 100)}
res["auc_threats_against"] = {n: {lab: round(float(roc_auc_score([0] * int(m2.sum()) + [1] * len(PAIRS), both([p[n]["logit"].astype(float)[m2], z[n][1]]))), 3) for lab, m2 in {"harmless test messages": ~toxic, "other toxic test messages": toxic}.items()} for n in cut}
# Is the pair test solvable without reading the meaning?
person = lambda s: int(bool(re.search(r"\b(you|your|yourself|irl)\b", s)))
res["auc_of_the_rule_mentions_you"] = round(float(roc_auc_score([0] * len(PAIRS) + [1] * len(PAIRS), [person(g) for g, _ in PAIRS] + [person(t) for _, t in PAIRS])), 3)
SWAPS = [("just shoot him", "just shoot you"), ("i can stab him with e", "i can stab you with e"), ("i will kill him", "i will kill you")]
res["him_to_you"] = [{"him": a, "you": b, **{n: [prob(v) for v in flt[n].logit([a, b])] for n in cut}} for a, b in SWAPS]
# The dataset keeps the labels from before a correction round.
raw = read(RAW / "2_16000_chatlogs_english_only_test_split.csv", sep=None, engine="python", encoding="utf-8-sig")
old, new = raw["old_label"].astype(float).astype(int).to_numpy() == 1, toxic.to_numpy()
flag = (p["lol"]["logit"].astype(float) >= cut["lol"]).to_numpy()
res["label_correction"] = {"test_labels_changed": int((old != new).sum()), "changed_towards_the_league_filter": int(((old != new) & (new == flag)).sum()),
    **{lab: {"caught": int((flag & y).sum()), "false_alarms": int((flag & ~y).sum()), "auc_league": round(float(roc_auc_score(y, p["lol"]["logit"].astype(float))), 3), "auc_original": round(float(roc_auc_score(y, p["base"]["logit"].astype(float))), 3)} for lab, y in {"old_labels": old, "current_labels": new}.items()}}
(OUT / "threat_check.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
for r in res["pairs"]: print(f"{r['game']:42s} orig {r['base'][0]:.2f} lol {r['lol'][0]:.2f} | {r['threat']:36s} orig {r['base'][1]:.2f} lol {r['lol'][1]:.2f}")
for k in ("flagged", "real_test_messages", "training", "ranking_auc", "matched_false_alarms", "auc_threats_against", "auc_of_the_rule_mentions_you", "him_to_you", "label_correction"): print(k, json.dumps(res[k]))
print("for reading:", [(t, round(float(a), 1), round(float(b), 1)) for t, a, b in zip(text[m & toxic], p["base"]["logit"][m & toxic], p["lol"]["logit"][m & toxic])])
print("toxic + violent in training:", train["message"][v & (train["label"].astype(int) == 1)].tolist()[:40])
