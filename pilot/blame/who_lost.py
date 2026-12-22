"""Pilot: does the answer to "who lost us the game?" depend on choices nobody sees?

A model predicts the winner from the final statistics of the ten players. For every
defeat, each of the five losing players gets a share of the prediction (Shapley
values over the five players). The most negative share is called "the player to blame",
as such a tool would do. This never says who was really at fault. As a check, the same
is done for the winning teams: a player who comes last there too is not being blamed for
the defeat, only marked down for the role.

Two choices are changed, one at a time:
  the model       logistic regression or gradient boosting, about equally accurate
  compared with   an average player of the same role, or an average player of any role
A third check copies the simplest tool: one row per player, a win model on that
player's statistics alone, and the lowest score in the losing team takes the blame.
Noise level: the same model with other average players drawn, or trained again on resampled matches.

Usage: uv run python pilot/blame/who_lost.py
Writes results/pilot/blame/who_lost.json.
"""
import json
from itertools import combinations
from math import factorial
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/pilot/blame"
ROLES = ["TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY"]
NAMES = dict(zip(ROLES, ["top", "jungle", "mid", "bot", "support"]))
STATS = ["kills", "deaths", "assists", "gold", "damage", "damage_taken", "creeps", "vision"]  # all per minute
BACKGROUND = 40


def load():
    """Array [match, team, role, stat] and whether team 0 won."""
    d = pd.read_csv(ROOT / "data/raw/lol-matches/matches.csv")
    d = d[d["queue_id"].isin([420, 440])].drop_duplicates(["match_id", "team_id", "team_position"])
    d = d[d["team_position"].isin(ROLES) & (d["game_duration"] >= 900)]
    d = d[d.groupby("match_id")["match_id"].transform("size") == 10]
    m = d["game_duration"] / 60
    src = {"kills": d["kills"], "deaths": d["deaths"], "assists": d["assists"], "gold": d["gold_earned"], "damage": d["total_damage_dealt_to_champions"], "damage_taken": d["total_damage_taken"],
           "creeps": d["total_minions_killed"] + d["neutral_minions_killed"], "vision": d["vision_score"]}
    for k, v in src.items():
        d["s_" + k] = v / m
    d["role"] = pd.Categorical(d["team_position"], ROLES)
    d = d.sort_values(["match_id", "team_id", "role"])
    x = d[["s_" + s for s in STATS]].to_numpy(float).reshape(-1, 2, 5, len(STATS))
    won = (d["win"].astype(str).str.upper() == "TRUE").to_numpy().reshape(-1, 2, 5)
    assert (won.min(axis=2) == won.max(axis=2)).all() and (won[:, 0, 0] != won[:, 1, 0]).all()
    return x, won[:, 0, 0].astype(int)


def both_sides(x, y):
    """Every match seen from both teams, so no side of the map is special."""
    return np.r_[x, x[:, ::-1]].reshape(2 * len(x), -1), np.r_[y, 1 - y]


def make(kind, seed):
    if kind == "logistic":
        return make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=2000))
    return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=8, l2_regularization=5, random_state=seed)


def logit(model, x):
    p = np.clip(model.predict_proba(x)[:, 1], 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


SETS = [s for n in range(6) for s in combinations(range(5), n)]


def shares(model, losers, background):
    """Shapley value of each losing player. background: [sample, role, stat]."""
    value = np.zeros((len(SETS), len(losers)))
    for j, s in enumerate(SETS):
        x = np.repeat(losers[:, None], len(background), axis=1)
        out = [r for r in range(5) if r not in s]
        x[:, :, 0, out] = background[None][:, :, out]
        value[j] = logit(model, x.reshape(len(losers) * len(background), -1)).reshape(len(losers), -1).mean(axis=1)
    at, phi = {s: j for j, s in enumerate(SETS)}, np.zeros((len(losers), 5))
    for r in range(5):
        for s in SETS:
            if r not in s:
                phi[:, r] += factorial(len(s)) * factorial(4 - len(s)) / 120 * (value[at[tuple(sorted(s + (r,)))]] - value[at[s]])
    assert np.allclose(phi.sum(axis=1), value[at[(0, 1, 2, 3, 4)]] - value[at[()]])  # shares add up
    return phi


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    x, y = load()
    res, store, pred = {"matches": len(y)}, {}, {"logistic": np.zeros(len(y)), "boosting": np.zeros(len(y))}
    for fold, (tr, te) in enumerate(KFold(5, shuffle=True, random_state=0).split(x)):
        rng = np.random.default_rng(fold)
        players = x[tr].reshape(-1, 5, len(STATS))
        same = players[rng.choice(len(players), BACKGROUND, replace=False)]
        anyone = players.reshape(-1, len(STATS))[rng.choice(players.shape[0] * 5, BACKGROUND * 5, replace=False)].reshape(BACKGROUND, 5, -1)
        redraw = players[rng.choice(len(players), BACKGROUND, replace=False)]
        winners = np.where(y[te][:, None, None, None] == 1, x[te], x[te][:, ::-1])
        losers = np.where(y[te][:, None, None, None] == 1, x[te][:, ::-1], x[te])  # losing team first
        for kind in pred:
            full = make(kind, fold).fit(*both_sides(x[tr], y[tr]))
            pred[kind][te] = full.predict_proba(x[te].reshape(len(te), -1))[:, 1]
            store.setdefault((kind, "role"), []).append(shares(full, losers, same))
            store.setdefault((kind, "anyone"), []).append(shares(full, losers, anyone))
            store.setdefault((kind, "redraw"), []).append(shares(full, losers, redraw))
            store.setdefault((kind, "role, winning teams"), []).append(shares(full, winners, same))
            store.setdefault((kind, "anyone, winning teams"), []).append(shares(full, winners, anyone))
            i = rng.choice(tr, len(tr))
            store.setdefault((kind, "resampled"), []).append(shares(make(kind, 100).fit(*both_sides(x[i], y[i])), losers, same))
        # The simplest tool: each player scored alone, without or with the averages of the role removed.
        flat, win = x[tr].reshape(-1, len(STATS)), np.repeat(np.c_[y[tr], 1 - y[tr]], 5)
        role_mean, role_sd = players.mean(axis=0), players.std(axis=0)
        scaled = (x[tr] - role_mean) / role_sd
        for name, a, b in (("ignores the role", flat, losers[:, 0]), ("knows the role", scaled.reshape(-1, len(STATS)), (losers[:, 0] - role_mean) / role_sd)):
            m = make("logistic", 0).fit(a, win)
            store.setdefault(("player alone", name), []).append(logit(m, b.reshape(-1, len(STATS))).reshape(-1, 5))
    s = {k: np.concatenate(v) for k, v in store.items()}
    blame = {k: v.argmin(axis=1) for k, v in s.items()}
    res["model"] = {k: {"accuracy": round(float(accuracy_score(y, p > 0.5)), 3), "auc": round(float(roc_auc_score(y, p)), 3)} for k, p in pred.items()}

    def differ(a, b):
        d = (blame[a] != blame[b]).astype(float)
        rng = np.random.default_rng(0)
        return {"different_player_blamed": round(float(d.mean()), 3), "ci95": [round(float(v), 3) for v in np.percentile(rng.choice(d, (2000, len(d))).mean(axis=1), [2.5, 97.5])]}

    res["disagreement"] = {"other model": differ(("logistic", "role"), ("boosting", "role")),
                           **{f"{name}, {k}": differ((k, "role"), (k, v)) for k in ("logistic", "boosting") for name, v in (("noise, other average players of the same role", "redraw"), ("noise, trained again on resampled matches", "resampled"))},
                           "other comparison, logistic": differ(("logistic", "role"), ("logistic", "anyone")), "other comparison, boosting": differ(("boosting", "role"), ("boosting", "anyone")),
                           "player alone, ignores or knows the role": differ(("player alone", "ignores the role"), ("player alone", "knows the role"))}
    res["last_place_by_role"] = {(f"{k[0]}, {k[1]}" if k[0] == "player alone" else f"{k[0]}, compared with {k[1]}"): {NAMES[r]: round(float((blame[k] == j).mean()), 3) for j, r in enumerate(ROLES)} for k in blame if k[1] not in ("resampled", "redraw")}
    (OUT / "who_lost.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
