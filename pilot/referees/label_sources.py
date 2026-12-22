"""Pilot: what does an AI learn when it is trained on referees' mistakes?

The same plays and the same model, trained on four versions of the labels:
  verdict   the league's later review (treated as the truth)
  referee   the live decisions, with the referees' own mistakes
  random    the verdicts, with as many misses and wrong calls placed at random
  matched   the verdicts, with as many misses and wrong calls as referees made in each call type
All are judged against the verdicts, on games the model has not seen.

Predictions written before the first run (docs/debates/2026-12-22-topic.md):
  1. "matched" is within 0.01 AUC of "referee" (wrong if it is 0.02 better)
  2. inside shooting fouls, "verdict" beats "referee" by less than 0.02 (wrong if 0.03 or more)
  3. trained on "referee", the model misses over 90% of real travels

Usage: uv run python pilot/referees/label_sources.py
Writes results/pilot/referees/label_sources.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/pilot/referees"
CATS = ["call_type", "period", "committing_side", "disadvantaged_side", "playoff"]
NUMS = ["seconds_left", "season", "committing_min", "disadvantaged_min", "attendance"]
REPEATS = 5


NO_DECISION = {}


def load():
    d = pd.read_csv(ROOT / "data/raw/l2m/L2M.csv", low_memory=False)
    # Some listed plays have no decision, often because the violation is only visible in slow video.
    blank = d[~d["decision"].isin(["CC", "CNC", "IC", "INC"])]
    NO_DECISION.update(plays=len(blank), travels=int(blank["call_type"].astype(str).str.contains("Traveling").sum()), visible_only_in_enhanced_video=int(blank["comments"].astype(str).str.contains("enhanced video", case=False).sum()))
    d = d[d["decision"].isin(["CC", "CNC", "IC", "INC"]) & d["call_type"].notna()]
    d = d[~d["call_type"].str.contains("Replay|Stoppage", case=False)]  # administrative rows, not decisions
    # "game_id" is missing for part of the seasons, so games are identified by "bkref_id".
    d = d.drop_duplicates(["bkref_id", "period", "time", "call_type", "committing", "disadvantaged", "decision", "comments"])
    d["seconds_left"] = pd.to_numeric(d["time_min"], errors="coerce") * 60 + pd.to_numeric(d["time_sec"], errors="coerce")
    d["truth"] = d["decision"].isin(["CC", "INC"]).astype(int)  # a violation happened
    d["referee"] = d["decision"].isin(["CC", "IC"]).astype(int)  # a violation was called
    common = d["call_type"].value_counts()
    d["call_type"] = d["call_type"].where(d["call_type"].map(common) >= 100, "Other")
    d = d.reset_index(drop=True)
    for c in CATS:
        d[c] = d[c].astype(str).astype("category")
    for c in NUMS:
        d[c] = pd.to_numeric(d[c], errors="coerce").astype(float)
    return d


def add_errors(d, rng, by_type):
    """Copy of the verdicts with the referees' number of misses and wrong calls."""
    y = d["truth"].to_numpy().copy()
    groups = d.groupby("call_type", observed=True).indices.values() if by_type else [np.arange(len(d))]
    for idx in groups:
        t, r = d["truth"].to_numpy()[idx], d["referee"].to_numpy()[idx]
        y[rng.choice(idx[t == 1], int(((t == 1) & (r == 0)).sum()), replace=False)] = 0
        y[rng.choice(idx[t == 0], int(((t == 0) & (r == 1)).sum()), replace=False)] = 1
    return y


def fit_predict(train, y, test, seed):
    m = HistGradientBoostingClassifier(categorical_features=CATS, random_state=seed, max_iter=150, learning_rate=0.06, early_stopping=False)
    return m.fit(train[CATS + NUMS], y).predict_proba(test[CATS + NUMS])[:, 1]


def within(y, p, kind):
    """AUC inside each call type, averaged by number of plays."""
    a, n = [], []
    for _, i in pd.Series(range(len(y))).groupby(kind.to_numpy()):
        i = i.to_numpy()
        if 0 < y[i].sum() < len(i):
            a.append(roc_auc_score(y[i], p[i]))
            n.append(len(i))
    return float(np.average(a, weights=n))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = load()
    names = ["verdict", "referee"] + [f"{k}_{r}" for k in ("random", "matched") for r in range(REPEATS)] + ["table_verdict", "table_referee"]
    pred = {k: np.zeros(len(d)) for k in names}
    for fold, (tr, te) in enumerate(GroupKFold(5).split(d, groups=d["bkref_id"])):
        train, test = d.iloc[tr].reset_index(drop=True), d.iloc[te]
        labels = {"verdict": train["truth"], "referee": train["referee"]}
        for r in range(REPEATS):
            rng = np.random.default_rng(1000 * fold + r)
            labels[f"random_{r}"], labels[f"matched_{r}"] = add_errors(train, rng, False), add_errors(train, rng, True)
        for k, y in labels.items():
            pred[k][te] = fit_predict(train, y, test, fold)
        for k in ("verdict", "referee"):  # no AI: the rate of each call type
            pred[f"table_{k}"][te] = test["call_type"].astype(str).map(labels[k].groupby(train["call_type"].astype(str)).mean()).to_numpy()
    y, kind = d["truth"].to_numpy(), d["call_type"].astype(str)
    shoot, travel = (kind == "Foul: Shooting").to_numpy(), (kind == "Turnover: Traveling").to_numpy()
    auc = {k: {"all": roc_auc_score(y, p), "inside_call_types": within(y, p, kind), "shooting_fouls": roc_auc_score(y[shoot], p[shoot])} for k, p in pred.items()}

    def summary(k, f):
        v = [f(n) for n in names if n == k or (n.startswith(k + "_") and not n.startswith("table"))]
        return {"mean": round(float(np.mean(v)), 4), "sd_over_repeats": round(float(np.std(v)), 4)}

    sources = ["verdict", "referee", "random", "matched", "table_verdict", "table_referee"]
    res = {"plays": len(d), "games": int(d["bkref_id"].nunique()), "violations": int(y.sum()), "missed_by_referees": int(((y == 1) & (d["referee"] == 0)).sum()), "wrong_calls": int(((y == 0) & (d["referee"] == 1)).sum()),
           "auc": {m: {k: summary(k, lambda n: auc[n][m]) for k in sources} for m in ("all", "inside_call_types", "shooting_fouls")},
           "real_travels_missed": {"referees": round(float(1 - d["referee"][travel & (y == 1)].mean()), 3), **{k: summary(k, lambda n: float((pred[n][travel & (y == 1)] < 0.5).mean())) for k in sources}},
           "all_violations_missed": {"referees": round(float(1 - d["referee"][y == 1].mean()), 3), **{k: summary(k, lambda n: float((pred[n][y == 1] < 0.5).mean())) for k in sources}}}
    # The 0.5 line depends on how many violations a model saw in training. Here every model may flag the same number of plays.
    top = {k: p >= np.sort(p)[::-1][int(y.sum()) - 1] for k, p in pred.items()}
    res["missed_when_all_flag_the_same_number_of_plays"] = {"all_violations": {k: summary(k, lambda n: float((~top[n])[y == 1].mean())) for k in sources}, "travels": {k: summary(k, lambda n: float((~top[n])[travel & (y == 1)].mean())) for k in sources},
                                                           "clean_travels_flagged": {k: summary(k, lambda n: float(top[n][travel & (y == 0)].mean())) for k in sources}}
    res["left_out_without_a_decision"] = NO_DECISION
    # Interval for the differences: resample whole games.
    games = list(d.groupby("bkref_id").indices.values())
    rng, boot = np.random.default_rng(0), {k: [] for k in ("matched_minus_referee", "random_minus_referee", "verdict_minus_referee", "verdict_minus_referee_shooting")}
    for _ in range(200):
        i = np.concatenate([games[g] for g in rng.integers(0, len(games), len(games))])
        a = {k: np.mean([roc_auc_score(y[i], pred[n][i]) for n in names if n == k or n.startswith(k + "_")]) for k in ("verdict", "referee", "random", "matched")}
        s = i[shoot[i]]
        for k in ("matched", "random", "verdict"):
            boot[f"{k}_minus_referee"].append(a[k] - a["referee"])
        boot["verdict_minus_referee_shooting"].append(roc_auc_score(y[s], pred["verdict"][s]) - roc_auc_score(y[s], pred["referee"][s]))
    res["difference_ci95"] = {k: [round(float(x), 4) for x in np.percentile(v, [2.5, 50, 97.5])] for k, v in boot.items()}
    (OUT / "label_sources.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
