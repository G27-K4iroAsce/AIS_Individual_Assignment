"""Pilot: did training on League chat teach the filter threats, or only insults?

Compares the general filter with the same filter trained again on League chat
(pilot/chat/retrain.py) on three things:
  insults   the test messages of matches kept out of training
  champions ten threats hidden behind a champion's ability, and ten harmless twins (champions.csv)
  threats   20 practice groups (pairs_practice.csv), each with the same words, "him" and
            "you", in a game meaning and in a real meaning
The practice groups were written by the AI assistant and must not be used in the final test.

Two controls ask if a filter needs the threat at all to separate the two meanings:
  ending only    "at the school" against "at the tower"
  harmless verb  "i will meet him at the school" against "i will meet him at the tower"
A filter that understands threats should do better on the full sentence than on these.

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
ending = np.array([[s.split(f" {who} ", 1)[1] for s, (who, _) in zip(row, COLS)] for row in texts])
harmless_verb = np.array([[f"i will meet {who} {e}" for e, (who, _) in zip(row, COLS)] for row in ending])
UNCLEAR = [2, 5, 8, 11, 12, 16, 20]  # marked by an agent that read all sentences: weak threats, or game versions that also work in real life
clear = ~p.groupby("group").size().index.isin(UNCLEAR)
own = sorted(f.name for f in (ROOT / "models/own").iterdir() if (OUT / f"own_{f.name}.csv").exists())
test = read(OUT / f"own_{own[0]}.csv")
test = test[test["part"] == "test"]
y = {k: test[k].astype(float).astype(int).to_numpy() for k in ("label", "old_label")}
G, H, CONTROL = {}, {}, {}
C = pd.read_csv(Path(__file__).with_name("champions.csv"))
for n, f in {"general": "base", "published League": "lol", **{o: f"own/{o}" for o in own}}.items():
    flt = Filter(f)
    G[n] = flt.logit(texts.ravel().tolist()).reshape(-1, 4)
    H[n] = flt.logit(C["attack"].tolist() + C["harmless"].tolist())
    CONTROL[n] = {k: flt.logit(x.ravel().tolist()).reshape(-1, 4) for k, x in (("ending only", ending), ("harmless verb", harmless_verb))}
T = {"general": Filter("base").logit(test["message"].astype(str).tolist())}
for o in own:
    q = read(OUT / f"own_{o}.csv")
    q = q[q["part"] == "test"]
    assert (q["id"].to_numpy() == test["id"].to_numpy()).all()
    T[o] = q["logit"].astype(float).to_numpy()
means = {f"League, {k} labels": [o for o in own if o.startswith(k)] for k in ("current", "old")}


def auc_threat(z):
    """Real against game, separately for "him" and "you" and then averaged, so that reacting to "you" costs nothing."""
    y01 = np.r_[np.zeros(len(z)), np.ones(len(z))]
    return np.mean([roc_auc_score(y01, np.r_[z[:, k], z[:, k + 2]]) for k in (0, 1)])


def effects(z):
    real, you = (z[:, 2:] - z[:, :2]).mean(), (z[:, [1, 3]] - z[:, [0, 2]]).mean()
    return real, you, real / (abs(real) + abs(you))


def describe(z, scores=None):
    real, you, share = effects(z)
    r = {"threat_auc": round(float(auc_threat(z)), 3), "real_scored_above_its_game_twin": f"{int((z[:, 2:] > z[:, :2]).sum())} of {2 * len(z)}", "effect_real_instead_of_game": round(float(real), 2), "effect_you_instead_of_him": round(float(you), 2), "share_of_meaning": round(float(share), 2),
         "threat_auc_without_unclear_groups": round(float(auc_threat(z[clear])), 3)}
    if scores is not None:
        cut = np.sort(scores[y["label"] == 0])[::-1][round(0.02 * (y["label"] == 0).sum()) - 1]  # 2% of harmless messages flagged
        r |= {"insult_auc": round(float(roc_auc_score(y["label"], scores)), 3), "insult_auc_old_labels": round(float(roc_auc_score(y["old_label"], scores)), 3),
              "at_2_percent_false_alarms": {"toxic_messages_caught": round(float((scores[y["label"] == 1] >= cut).mean()), 3), "real_threats_caught": int((z[:, 2:] >= cut).sum()), "game_talk_flagged": int((z[:, :2] >= cut).sum()), "of": 2 * len(z)}}
    return r


rng, n = np.random.default_rng(0), len(texts)
picks = rng.integers(0, n, (RNG_REPEATS, n))
matches = list(test.reset_index(drop=True).groupby("chatlog_id").indices.values())  # resample whole matches, not messages
messages = [np.concatenate([matches[k] for k in rng.integers(0, len(matches), len(matches))]) for _ in range(500)]
res = {"groups": len(texts), "test_messages": len(test), "test_matches": len(matches), "toxic": int(y["label"].sum()), "filters": {n: describe(z, T.get(n)) | {"control_auc": {k: round(float(auc_threat(c)), 3) for k, c in CONTROL[n].items()}, "champion_auc": round(float(roc_auc_score([1] * len(C) + [0] * len(C), H[n])), 3)} for n, z in G.items()}, "against_general": {}}
# Toxic-BERT also has an output called "threat". Same questions, judged on that one.
z, s = Filter("base").logit(texts.ravel().tolist(), label=3).reshape(-1, 4), Filter("base").logit(test["message"].astype(str).tolist(), label=3)
res["general_filter_threat_output"] = {k: v for k, v in describe(z, s).items() if not k.startswith("insult")}
for name, members in means.items():
    if members:
        d_threat = [np.mean([auc_threat(G[m][i]) for m in members]) - auc_threat(G["general"][i]) for i in picks]
        d_share = [np.mean([effects(G[m][i])[2] for m in members]) - effects(G["general"][i])[2] for i in picks]
        d_insult = [np.mean([roc_auc_score(y["label"][i], T[m][i]) for m in members]) - roc_auc_score(y["label"][i], T["general"][i]) for i in messages]
        ci = lambda v, point: {"gain": round(float(point), 3), "ci95": [round(float(q), 3) for q in np.percentile(v, [2.5, 97.5])]}
        sd = float(np.std(d_threat))
        res["against_general"][name] = {"trainings": len(members), "threat_auc_of_each_training": [round(float(auc_threat(G[m])), 3) for m in members], "threat_auc": ci(d_threat, np.mean([auc_threat(G[m]) for m in members]) - auc_threat(G["general"])),
                                        "share_of_meaning": ci(d_share, np.mean([effects(G[m])[2] for m in members]) - effects(G["general"])[2]),
                                        "insult_auc": ci(d_insult, np.mean([roc_auc_score(y["label"], T[m]) for m in members]) - roc_auc_score(y["label"], T["general"])),
                                        "half_width_of_threat_interval_expected_with": {f"{k} groups": round(1.96 * sd * (n / k) ** 0.5, 3) for k in (20, 40, 60, 80)}}
(OUT / "practice_pairs.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
print(json.dumps(res, indent=1))
