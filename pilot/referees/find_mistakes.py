"""Pilot: can a label-cleaning tool find the referees' mistakes?

Such tools train a model on the labels as they are, and point at the plays where the
model disagrees with the label (the idea behind confident learning, Northcutt et al., 2021).
Here the tool looks for violations among the plays where no violation was called.
The league's review says which of them were real mistakes. Three versions of the labels:
  referee   the live decisions, with the referees' own mistakes
  random    the verdicts, with as many mistakes placed at random
  matched   the verdicts, with as many mistakes as referees made in each call type

Prediction written before the first run: the tool finds random mistakes more easily than
the referees' own (AUC at least 0.05 higher). Wrong if the gap is smaller.

Usage: uv run python pilot/referees/find_mistakes.py
Writes results/pilot/referees/find_mistakes.json.
"""
import json

import numpy as np
from label_sources import OUT, add_errors, fit_predict, load
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

REPEATS = 3


def look(d, given, p):
    """How well the model's doubt points at the wrong labels among plays labelled "no violation"."""
    silent = given == 0
    wrong, doubt, travel = (d["truth"].to_numpy() == 1)[silent], p[silent], (d["call_type"] == "Turnover: Traveling").to_numpy()[silent]
    n = int(wrong.sum())
    order = np.argsort(-doubt, kind="stable")
    rule = doubt >= p[given == 1].mean()  # confident learning: as sure as for an average called violation
    inside = [(roc_auc_score(wrong[k], doubt[k]), len(k)) for k in d[silent].reset_index(drop=True).groupby("call_type", observed=True).indices.values() if 0 < wrong[k].sum() < len(k)]
    return {"mistakes": n, "plays_searched": int(silent.sum()), "chance": float(wrong.mean()), "auc": roc_auc_score(wrong, doubt), "auc_inside_call_types": float(np.average([a for a, _ in inside], weights=[w for _, w in inside])),
            "right_when_checking_as_many_plays_as_there_are_mistakes": float(wrong[order[:n]].mean()), "right_in_first_500": float(wrong[order[:500]].mean()),
            "standard_rule": {"plays_flagged": int(rule.sum()), "right": float(wrong[rule].mean()), "mistakes_found": float(rule[wrong].mean()), "missed_travels_found": float(rule[wrong & travel].mean())}}


def main():
    d = load()
    labels = {"referee": d["referee"].to_numpy()}
    for r in range(REPEATS):
        rng = np.random.default_rng(r)
        labels[f"random_{r}"], labels[f"matched_{r}"] = add_errors(d, rng, False), add_errors(d, rng, True)
    pred = {k: np.zeros(len(d)) for k in labels}
    for fold, (tr, te) in enumerate(GroupKFold(5).split(d, groups=d["bkref_id"])):
        for k, y in labels.items():
            pred[k][te] = fit_predict(d.iloc[tr], y[tr], d.iloc[te], fold)
    each = {k: look(d, labels[k], pred[k]) for k in labels}

    def mean(rows):
        return {k: mean([r[k] for r in rows]) if isinstance(rows[0][k], dict) else float(np.mean([r[k] for r in rows])) for k in rows[0]}

    res = {"plays": len(d), "mean_over_repeats": {g: mean([v for k, v in each.items() if k.startswith(g)]) for g in ("referee", "random", "matched")}, "labels": each}
    # Interval for the gap: resample whole games.
    games, truth = list(d.groupby("bkref_id").indices.values()), d["truth"].to_numpy()
    rng, gap = np.random.default_rng(0), {"random": [], "matched": []}
    for _ in range(200):
        i = np.concatenate([games[g] for g in rng.integers(0, len(games), len(games))])
        a = {k: roc_auc_score(truth[i][labels[k][i] == 0], pred[k][i][labels[k][i] == 0]) for k in labels}
        for name, v in gap.items():
            v.append(np.mean([a[f"{name}_{r}"] for r in range(REPEATS)]) - a["referee"])
    res["auc_gap_to_referee_ci95"] = {k: [round(float(x), 4) for x in np.percentile(v, [2.5, 50, 97.5])] for k, v in gap.items()}
    clean = lambda x: {k: clean(v) for k, v in x.items()} if isinstance(x, dict) else round(x, 4) if isinstance(x, float) else x
    (OUT / "find_mistakes.json").write_text(json.dumps(clean(res), indent=2), encoding="utf-8")
    print(json.dumps(clean(res), indent=1))


if __name__ == "__main__":
    main()
