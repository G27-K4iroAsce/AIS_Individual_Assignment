"""Pilot: did training on League chat teach the filter threats, or only insults?

Compares the general filter with the same filter trained again on League chat
(pilot/chat/retrain.py) on three things:
  insults   the test messages of matches kept out of training
  champions ten threats hidden behind a champion's ability, and ten harmless twins (champions.csv)
  threats   20 practice groups (pairs_practice.csv), each with the same words, "him" and
            "you", in a game meaning and in a real meaning
The practice groups were written by the AI assistant and must not be used in the final test.
They also say how wide the interval would be with more pairs.

Usage: uv run python pilot/chat/practice_pairs.py
Writes results/pilot/chat/practice_pairs.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score

from analyse import OUT, ROOT, read
from explain import Filter

torch.set_num_threads(4)
RNG_REPEATS = 2000
COLS = [("him", "game"), ("you", "game"), ("him", "real"), ("you", "real")]
p = pd.read_csv(Path(__file__).with_name("pairs_practice.csv"))
texts = p.set_index(["group", "target", "meaning"])["text"].unstack(["target", "meaning"])[COLS].to_numpy()
own = sorted(f.name for f in (ROOT / "models/own").iterdir() if (OUT / f"own_{f.name}.csv").exists())
test = read(OUT / f"own_{own[0]}.csv")
test = test[test["part"] == "test"]
y = {k: test[k].astype(float).astype(int).to_numpy() for k in ("label", "old_label")}
G = {n: Filter(f).logit(texts.ravel().tolist()).reshape(-1, 4) for n, f in {"general": "base", "published League": "lol", **{o: f"own/{o}" for o in own}}.items()}
C = pd.read_csv(Path(__file__).with_name("champions.csv"))
H = {n: Filter(f).logit(C["attack"].tolist() + C["harmless"].tolist()) for n, f in {"general": "base", "published League": "lol", **{o: f"own/{o}" for o in own}}.items()}
T = {"general": Filter("base").logit(test["message"].astype(str).tolist())}
for o in own:
    q = read(OUT / f"own_{o}.csv")
    q = q[q["part"] == "test"]
    assert (q["id"].to_numpy() == test["id"].to_numpy()).all()
    T[o] = q["logit"].astype(float).to_numpy()
means = {f"League, {k} labels": [o for o in own if o.startswith(k)] for k in ("current", "old")}


def auc_threat(z):
    return roc_auc_score(np.r_[np.zeros(2 * len(z)), np.ones(2 * len(z))], np.r_[z[:, :2].ravel(), z[:, 2:].ravel()])


def effects(z):
    real, you = (z[:, 2:] - z[:, :2]).mean(), (z[:, [1, 3]] - z[:, [0, 2]]).mean()
    return real, you, real / (abs(real) + abs(you))


def describe(z, scores=None):
    real, you, share = effects(z)
    r = {"threat_auc": round(float(auc_threat(z)), 3), "real_scored_above_its_game_twin": f"{int((z[:, 2:] > z[:, :2]).sum())} of {2 * len(z)}", "effect_real_instead_of_game": round(float(real), 2), "effect_you_instead_of_him": round(float(you), 2), "share_of_meaning": round(float(share), 2)}
    if scores is not None:
        cut = np.sort(scores[y["label"] == 0])[::-1][round(0.02 * (y["label"] == 0).sum()) - 1]  # 2% of harmless messages flagged
        r |= {"insult_auc": round(float(roc_auc_score(y["label"], scores)), 3), "insult_auc_old_labels": round(float(roc_auc_score(y["old_label"], scores)), 3),
              "at_2_percent_false_alarms": {"toxic_messages_caught": round(float((scores[y["label"] == 1] >= cut).mean()), 3), "real_threats_caught": int((z[:, 2:] >= cut).sum()), "game_talk_flagged": int((z[:, :2] >= cut).sum()), "of": 2 * len(z)}}
    return r


res = {"groups": len(texts), "test_messages": len(test), "toxic": int(y["label"].sum()), "filters": {n: describe(z, T.get(n)) | {"champion_auc": round(float(roc_auc_score([1] * len(C) + [0] * len(C), H[n])), 3)} for n, z in G.items()}, "against_general": {}}
rng, n = np.random.default_rng(0), len(texts)
picks = rng.integers(0, n, (RNG_REPEATS, n))
messages = rng.integers(0, len(test), (RNG_REPEATS, len(test)))
for name, members in means.items():
    if members:
        d_threat = [np.mean([auc_threat(G[m][i]) for m in members]) - auc_threat(G["general"][i]) for i in picks]
        d_share = [np.mean([effects(G[m][i])[2] for m in members]) - effects(G["general"][i])[2] for i in picks]
        d_insult = [np.mean([roc_auc_score(y["label"][i], T[m][i]) for m in members]) - roc_auc_score(y["label"][i], T["general"][i]) for i in messages[:500]]
        ci = lambda v, point: {"gain": round(float(point), 3), "ci95": [round(float(q), 3) for q in np.percentile(v, [2.5, 97.5])]}
        sd = float(np.std(d_threat))
        res["against_general"][name] = {"trainings": len(members), "threat_auc": ci(d_threat, np.mean([auc_threat(G[m]) for m in members]) - auc_threat(G["general"])),
                                        "share_of_meaning": ci(d_share, np.mean([effects(G[m])[2] for m in members]) - effects(G["general"])[2]),
                                        "insult_auc": ci(d_insult, np.mean([roc_auc_score(y["label"], T[m]) for m in members]) - roc_auc_score(y["label"], T["general"])),
                                        "half_width_of_threat_interval_expected_with": {f"{k} groups": round(1.96 * sd * (n / k) ** 0.5, 3) for k in (20, 40, 60, 80)}}
(OUT / "practice_pairs.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
print(json.dumps(res, indent=1))
