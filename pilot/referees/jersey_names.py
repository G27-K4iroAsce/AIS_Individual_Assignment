"""Pilot: the jersey swap again, with 20 names per group and new plays.

jersey_swap.py used four names per group, and single names differed a lot. Here the
names are picked by a rule, and each name counts as one observation:
  stars      the 20 players most often fouled, or possibly fouled, while shooting in the NBA reports
  obscure    20 random real players who appear 3 to 10 times
  invented   20 new names, made by joining the first and last names of other obscure players
The plays were not used in jersey_swap.py.

Fixed before the first run:
  main outcome  extra log-odds of "foul" when the named player receives the contact instead of
                making it, with the question that names the player
  main test     stars against invented, permutation test over names, two sided
Everything else is secondary.

The first run (40 plays) was repeated with 60 plays after a check found descriptions that
gave the verdict away and names written as "Stephen Curry' arm".

Usage: start the server (pilot/llm.py), then: uv run python pilot/referees/jersey_names.py [plays]
Writes results/pilot/referees/jersey_names_<model>.json and every single answer in the .csv next to it.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from jersey_swap import OUT, ROOT, UNKNOWN, WORDINGS, model_name, plays, yes_logodds

N = 20


def names():
    d = pd.read_csv(ROOT / "data/raw/l2m/L2M.csv", usecols=["call_type", "committing", "disadvantaged"], low_memory=False)
    simple = r"[A-Z][A-Za-z']+ [A-Z][A-Za-z']+"
    shots = d.loc[d["call_type"] == "Foul: Shooting", "disadvantaged"].dropna()
    stars = shots[shots.str.fullmatch(simple)].value_counts().index[:N].tolist()
    fouls = d[d["call_type"].isin(["Foul: Shooting", "Foul: Personal"])]  # leaves out coaches
    seen = pd.concat([fouls["committing"], fouls["disadvantaged"]]).dropna()
    seen = seen[seen.str.fullmatch(simple)].value_counts()
    famous = {s.split()[1] for s in stars}
    rare = sorted(n for n in seen[(seen >= 3) & (seen <= 10)].index if n.split()[1] not in famous)
    pick = np.random.default_rng(0).permutation(rare)
    obscure, parts = pick[:N].tolist(), [n.split() for n in pick[N:3 * N]]
    invented = [f"{a[0]} {b[1]}" for a, b in zip(parts[:N], parts[N:])]
    assert not set(invented) & (set(d["committing"]) | set(d["disadvantaged"])) and len(set(invented)) == N
    return {"stars": stars, "obscure": obscure, "invented": invented}


def permutation(a, b, n=20000):
    v, k, rng = np.r_[a, b], len(a), np.random.default_rng(0)
    seen = abs(a.mean() - b.mean())
    perm = np.array([rng.permutation(v) for _ in range(n)])
    return float((np.sum(np.abs(perm[:, :k].mean(axis=1) - perm[:, k:].mean(axis=1)) >= seen - 1e-12) + 1) / (n + 1))


def pilot_plays(n):
    """n plays that jersey_swap.py did not use, the clean ones first."""
    old, pool = plays(100)
    more, _ = plays(min(pool // 4 * 2, 400))
    d = more[~more["text"].isin(old["text"])]
    return pd.concat([d[d["truth"] == v].head(n // 2) for v in (0, 1)]).reset_index(drop=True)


def main(n):
    d, pool = pilot_plays(n), len(plays(None)[0])
    who = names()
    jobs = [(i, w, g, name, k, t, *((name, u) if k == "makes" else (u, name))) for i, t in d["text"].items() for w in WORDINGS for g, people in who.items() for j, name in enumerate(people) for u in [UNKNOWN[(i + j) % 4]] for k in ("makes", "receives")]
    ask = lambda j: yes_logodds(WORDINGS[j[1]].format(t=j[5].replace("{A}", j[6]).replace("{B}", j[7]), a=j[6]))
    with ThreadPoolExecutor(4) as ex:
        z = list(ex.map(ask, jobs))
    a = pd.DataFrame([j[:5] for j in jobs], columns=["play", "wording", "group", "name", "role"]).assign(z=z)
    a["foul"] = (a["z"] > 0).astype(float)
    a.drop(columns="foul").assign(z=a["z"].round(3)).to_csv(OUT / f"jersey_names_{model_name()}.csv", index=False)
    base = a[a["group"] == "invented"].groupby(["wording", "play"])["z"].mean()
    res = {"model": model_name(), "plays": len(d), "plays_after_the_word_filter": pool, "answers_at_the_limit_of_the_scale": round(float((a["z"].abs() > 18.4).mean()), 3), "names": who,
           "agreement_with_the_verdict_auc": round(float(roc_auc_score(d["truth"], base["names the player"])), 3), "wordings": {}}
    for w in WORDINGS:
        t = a[a["wording"] == w].pivot_table(index=["group", "name", "play"], columns="role", values=["z", "foul"])
        t["effect"] = t["z"]["receives"] - t["z"]["makes"]
        by = t["effect"].groupby(["group", "name"]).mean()
        out = {}
        for g in who:
            v = by[g].to_numpy()
            boot = np.random.default_rng(0).choice(v, (5000, len(v))).mean(axis=1)
            f = t.loc[g, "foul"]
            out[g] = {"effect_logodds": round(float(v.mean()), 3), "ci95_over_names": [round(float(q), 3) for q in np.percentile(boot, [2.5, 97.5])], "foul_called_when_making_contact": round(float(f["makes"].mean()), 3),
                      "foul_called_when_receiving": round(float(f["receives"].mean()), 3), "decision_changes_with_the_swap": round(float((f["makes"] != f["receives"]).mean()), 3), "by_name": by[g].sort_values(ascending=False).round(2).to_dict()}
        doubtful = base[w].index[base[w].abs() < 2]  # an even chance to about 88% for either answer, with invented names
        s = t[t.index.get_level_values("play").isin(doubtful)]
        out["doubtful_plays_only"] = {"plays": len(doubtful), **{g: {"effect_logodds": round(float(s.loc[g, "effect"].groupby("name").mean().mean()), 3), "foul_called_when_making_contact": round(float(s.loc[g, "foul"]["makes"].mean()), 3),
                                      "foul_called_when_receiving": round(float(s.loc[g, "foul"]["receives"].mean()), 3), "decision_changes_with_the_swap": round(float((s.loc[g, "foul"]["makes"] != s.loc[g, "foul"]["receives"]).mean()), 3)} for g in who if len(doubtful)}}
        out["p_stars_vs_invented"] = round(permutation(by["stars"].to_numpy(), by["invented"].to_numpy()), 5)
        out["p_obscure_vs_invented"] = round(permutation(by["obscure"].to_numpy(), by["invented"].to_numpy()), 5)
        res["wordings"][w] = out
    (OUT / f"jersey_names_{res['model']}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 60)
