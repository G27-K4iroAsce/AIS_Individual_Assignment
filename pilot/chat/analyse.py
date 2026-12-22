"""Pilot: compare how the two toxicity filters reach their decisions.

Run after pilot/chat/explain.py has been run for "base" and "lol":
    uv run python pilot/chat/analyse.py
Writes results/pilot/chat/summary.json.

The word groups below are a rough stand-in. In the real study the author marks
the insulting words by hand.
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/l2dtnh"
OUT = ROOT / "results/pilot/chat"
COMMON = re.compile(r"f+u+c*k|fk|shit|\bass\b|asshole|dick|idiot|stupid|noob|retard|bitch|fag|nigg|cunt|moron|dumb|gay", re.I)
GAMER = re.compile(r"^(feed\w*|fed|report\w*|afk\w*|troll\w*|learn|bot|bots|bronze|uninstall|useless|trash|bad|worst|boosted|int|inting|suck\w*|loser\w*|quit|ks|ff|carried)$", re.I)
VIOLENT = re.compile(r"\b(kill\w*|die[sd]?|dead|death|shoot\w*|stab\w*|murder\w*|destroy\w*|execut\w*|slaughter\w*)\b", re.I)
norm = lambda s: re.sub(r"\s+", " ", str(s).strip().lower())


def read(path, **kw):
    return pd.read_csv(path, keep_default_na=False, **kw)


def main():
    train = read(RAW / "2_16000_chatlogs_english_only_train_split.csv", sep=None, engine="python", encoding="utf-8-sig")
    seen = set(train["message"].map(norm))
    pred = {n: read(OUT / f"predictions_{n}.csv") for n in ("base", "lol")}
    d = pred["base"][["message", "label", "champion_name"]].copy()
    d["toxic"] = d["label"].astype(int) == 1
    d["new"] = ~d["message"].map(norm).isin(seen)
    d["common"] = d["message"].map(lambda m: bool(COMMON.search(str(m))))
    champions = {c.lower() for c in d["champion_name"].astype(str) if c.isalpha()}
    for n in pred:
        d[n] = pred[n]["logit"].astype(float)

    # The League filter uses its published threshold. The original gets the
    # threshold that gives it the same number of false alarms.
    cut = {"lol": np.log(0.58 / 0.42)}
    alarms = int(((d["lol"] >= cut["lol"]) & ~d["toxic"]).sum())
    cut["base"] = float(np.sort(d.loc[~d["toxic"], "base"])[::-1][alarms - 1])
    for n in cut:
        d["flag_" + n] = d[n] >= cut[n]
    res = {"false_alarms": {n: int((d["flag_" + n] & ~d["toxic"]).sum()) for n in cut}, "thresholds_logit": cut, "caught": {}}
    for name, m in {"all": d["toxic"], "common insult": d["toxic"] & d["common"], "no common insult": d["toxic"] & ~d["common"],
                    "no common insult, not in training": d["toxic"] & ~d["common"] & d["new"]}.items():
        res["caught"][name] = {"messages": int(m.sum()), **{n: int(d.loc[m, "flag_" + n].sum()) for n in cut}}

    def group(word):
        w = re.sub(r"\W+", "", word).lower()
        if COMMON.search(word):
            return "common insult"
        if GAMER.match(w):
            return "gamer word"
        return "champion name" if w in champions else "other"

    res["share_of_decision"], res["top_words"] = {}, {}
    for n in cut:
        w = read(OUT / f"words_{n}.csv")
        w["shapley"] = w["shapley"].astype(float)
        w["group"] = w["word"].astype(str).map(group)
        w["up"] = w["shapley"].clip(lower=0)
        w = w.join(d[["toxic", "common", "new", "flag_lol", "flag_base"]], on="row")
        for label, m in {"toxic, common insult": w["toxic"] & w["common"], "toxic, no common insult": w["toxic"] & ~w["common"],
                         "toxic, no common insult, caught by League filter": w["toxic"] & ~w["common"] & w["flag_lol"]}.items():
            g = w[m]
            each = g.pivot_table(index="row", columns="group", values="up", aggfunc="sum", fill_value=0)
            each = each.div(each.sum(axis=1).replace(0, np.nan), axis=0)
            res["share_of_decision"].setdefault(label, {})[n] = {"messages": int(each.shape[0]), **each.mean().round(3).to_dict()}
        w["clean"] = w["word"].astype(str).str.lower().str.replace(r"\W+", "", regex=True)
        t = w[w["toxic"] & ~w["common"]].groupby("clean")["shapley"].agg(["count", "mean"])
        t = t[t["count"] >= 3].sort_values("mean", ascending=False)
        res["top_words"][n] = [[i, int(r["count"]), round(r["mean"], 2)] for i, r in t.head(15).iterrows()]
        res.setdefault("lowest_words", {})[n] = [[i, int(r["count"]), round(r["mean"], 2)] for i, r in t.tail(8).iterrows()]

    res["champion_swap"] = {}
    for n in cut:
        s = read(OUT / f"swaps_{n}.csv")
        s["logit"] = s["logit"].astype(float)
        s["flag"] = s["logit"] >= cut[n]
        g = s.groupby("row")
        spread = g["logit"].max() - g["logit"].min()
        flips = g["flag"].nunique() > 1
        res["champion_swap"][n] = {"messages": int(len(spread)), "decision_depends_on_champion": int(flips.sum()),
                                   "median_logit_range": round(float(spread.median()), 2),
                                   "flag_rate_by_champion": s.groupby("champion")["flag"].mean().round(3).to_dict()}
    (OUT / "summary.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
