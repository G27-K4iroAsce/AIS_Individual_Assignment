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

Added after an agent tested the first version, which explained the gap by travels alone:
  same mistakes   the referees' mistakes, searched by a tool that learned from other labels.
                  Are these plays hard to find even for a tool without the referees' habits?
  left out        the same search without travels, and without the easy call types
                  (over 85% real violations)
  no AI           the violation rate of each call type instead of a model
  other model     logistic regression instead of boosted trees
  inside types    matched against the referees' mistakes inside each call type, with and without
                  fouls made on purpose. Random mistakes land on those, and referees never miss them

Usage: uv run python pilot/referees/find_mistakes.py
Writes results/pilot/referees/find_mistakes.json.
"""
import json

import numpy as np
import pandas as pd
from label_sources import CATS, NUMS, OUT, add_errors, fit_predict, load
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

REPEATS = 3
TAKE = "intentional|take foul|deliberate"  # fouls made on purpose to stop the clock, which nobody misses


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


def inside_gap(d, labels, pred, repeats=100):
    """AUC inside call types, and how much easier matched mistakes are than the referees' own. Resamples games."""
    truth, codes, games = d["truth"].to_numpy(), pd.factorize(d["call_type"].astype(str))[0], list(d.groupby("bkref_id").indices.values())

    def one(k, i):
        i = i[labels[k][i] == 0]
        parts = [(roc_auc_score(truth[j], pred[k][j]), len(j)) for c in np.unique(codes[i]) for j in [i[codes[i] == c]] if 0 < truth[j].sum() < len(j)]
        return np.average([a for a, _ in parts], weights=[w for _, w in parts])

    both = lambda i: (one("referee", i), np.mean([one(f"matched_{r}", i) for r in range(REPEATS)]))
    rng, now = np.random.default_rng(1), both(np.arange(len(d)))
    gap = [b - a for a, b in (both(np.concatenate([games[g] for g in rng.integers(0, len(games), len(games))])) for _ in range(repeats))]
    return {"referee": float(now[0]), "matched": float(now[1]), "gap": float(now[1] - now[0]), "ci95": [float(x) for x in np.percentile(gap, [2.5, 97.5])]}


def main():
    d = load()
    labels = {"referee": d["referee"].to_numpy()}
    for r in range(REPEATS):
        rng = np.random.default_rng(r)
        labels[f"random_{r}"], labels[f"matched_{r}"] = add_errors(d, rng, False), add_errors(d, rng, True)
    truth, kind = d["truth"].to_numpy(), d["call_type"].astype(str)
    pred, table, line = ({k: np.zeros(len(d)) for k in (*labels, "verdict")} for _ in range(3))
    x = pd.concat([pd.get_dummies(d[CATS]).astype(float), d[NUMS].fillna(d[NUMS].median())], axis=1).to_numpy()
    for fold, (tr, te) in enumerate(GroupKFold(5).split(d, groups=d["bkref_id"])):
        for k, y in {**labels, "verdict": truth}.items():
            pred[k][te] = fit_predict(d.iloc[tr], y[tr], d.iloc[te], fold)
            table[k][te] = kind.iloc[te].map(pd.Series(y[tr]).groupby(kind.iloc[tr].to_numpy()).mean()).fillna(0)
            if k in ("referee", "random_0"):
                line[k][te] = make_pipeline(StandardScaler(), LogisticRegression(max_iter=300)).fit(x[tr], y[tr]).predict_proba(x[te])[:, 1]
    each = {k: look(d, labels[k], pred[k]) for k in labels}

    def mean(rows):
        return {k: mean([r[k] for r in rows]) if isinstance(rows[0][k], dict) else float(np.mean([r[k] for r in rows])) for k in rows[0]}

    res = {"plays": len(d), "mean_over_repeats": {g: mean([v for k, v in each.items() if k.startswith(g)]) for g in ("referee", "random", "matched")}, "labels": each}

    def auc(k, p, keep=True):
        i = (labels[k] == 0) & keep
        return float(roc_auc_score(truth[i], p[i]))

    pair, travel = ("referee", "random_0"), (kind == "Turnover: Traveling").to_numpy()
    easy = kind.map(d.groupby(kind)["truth"].mean()).to_numpy() > 0.85
    missed = d[truth == 1].assign(kind=kind, miss=1 - d["referee"])
    found = (truth == 1) & (labels["referee"] == 0)
    rank = pd.Series(pred["referee"][labels["referee"] == 0]).rank(pct=True).to_numpy()
    by_type = pd.DataFrame({"kind": kind[found].to_numpy(), "rank": rank[found[labels["referee"] == 0]]}).groupby("kind")["rank"].agg(["mean", "size"]).join(missed.groupby("kind")["miss"].mean())
    by_type = by_type[by_type["size"] >= 20]
    res["checks"] = {"auc_on_the_referees_mistakes_by_what_the_tool_learned_from": {k: auc("referee", pred[k]) for k in ("referee", "random_0", "matched_0", "verdict")},
                     "auc_on_random_mistakes_when_the_tool_learned_from_referees": auc("random_0", pred["referee"]),
                     "auc_without_travels": {k: auc(k, pred[k], ~travel) for k in pair}, "auc_without_easy_types": {k: auc(k, pred[k], ~easy) for k in pair},
                     "right_in_first_500_without_easy_types": {k: float(truth[i][np.argsort(-pred[k][i], kind="stable")[:500]].mean()) for k in pair for i in [(labels[k] == 0) & ~easy]},
                     "auc_no_ai": {k: auc(k, table[k]) for k in pair}, "auc_logistic_regression": {k: auc(k, line[k]) for k in pair},
                     "call_types_with_20_misses": {"types": len(by_type), "spearman_miss_rate_and_rank": float(spearmanr(by_type["miss"], by_type["mean"])[0]), "lowest_ranked": by_type.sort_values("mean").head(5).round(3).to_dict("index")}}
    # Interval for the gap: resample whole games.
    games = list(d.groupby("bkref_id").indices.values())
    rng, gap = np.random.default_rng(0), {"random": [], "matched": []}
    for _ in range(200):
        i = np.concatenate([games[g] for g in rng.integers(0, len(games), len(games))])
        a = {k: roc_auc_score(truth[i][labels[k][i] == 0], pred[k][i][labels[k][i] == 0]) for k in labels}
        for name, v in gap.items():
            v.append(np.mean([a[f"{name}_{r}"] for r in range(REPEATS)]) - a["referee"])
    res["auc_gap_to_referee_ci95"] = {k: [round(float(x), 4) for x in np.percentile(v, [2.5, 50, 97.5])] for k, v in gap.items()}
    # The same inside call types, so that where the mistakes fall no longer matters.
    res["inside_call_types_matched_minus_referee"] = {"all_plays": inside_gap(d, labels, pred)}
    take = d["comments"].astype(str).str.contains(TAKE, case=False)
    part = d[~take].reset_index(drop=True)
    again = {"referee": part["referee"].to_numpy(), **{f"matched_{r}": add_errors(part, np.random.default_rng(r), True) for r in range(REPEATS)}}
    p2 = {k: np.zeros(len(part)) for k in (*again, "verdict")}
    for fold, (tr, te) in enumerate(GroupKFold(5).split(part, groups=part["bkref_id"])):
        for k, y in {**again, "verdict": part["truth"].to_numpy()}.items():
            p2[k][te] = fit_predict(part.iloc[tr], y[tr], part.iloc[te], fold)
    res["inside_call_types_matched_minus_referee"] |= {"take_fouls_left_out": int(take.sum()), "without_take_fouls": inside_gap(part, again, p2),
                                                       "without_take_fouls_tool_trained_on_the_verdicts": inside_gap(part, again, {k: p2["verdict"] for k in again})}
    clean = lambda x: {k: clean(v) for k, v in x.items()} if isinstance(x, dict) else [clean(v) for v in x] if isinstance(x, list) else round(x, 4) if isinstance(x, float) else x
    (OUT / "find_mistakes.json").write_text(json.dumps(clean(res), indent=2), encoding="utf-8")
    print(json.dumps(clean(res), indent=1))


if __name__ == "__main__":
    main()
