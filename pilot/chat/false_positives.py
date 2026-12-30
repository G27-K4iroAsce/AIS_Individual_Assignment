"""False positives: how often does a filter flag someone who did nothing? Added after the results.

The rules are in docs/experiment-plan.md ("False positives: is someone flagged who did nothing?"), written before any score of
the two extra comparisons was seen. It only reads the League scores that the trainings saved, so it takes about a minute.

First number: recall (share of the toxic test messages that are found) when only 1% of the harmless validation messages pass
the line. Then, at the usual line of 0.5: the false positive rate, the same for harmless messages with "kill" or "destroy",
the players without any toxic message who get a flag, the precision and F0.5. A player is a champion on one side of one match.

Usage: uv run python pilot/chat/false_positives.py main      (only the main study)
       uv run python pilot/chat/false_positives.py all       (also recipe.py and longer.py, after all their trainings)
Writes results/study/false_positives.json.
"""
import json
import sys

import numpy as np
import pandas as pd

import amount as a
from retrain import data

STUDY, SIZES, SEEDS, AFTER, DRAWS = a.ROOT / "results/study", (1000, 2000, 7981), range(5), f"step_{a.STEPS}", 10000
GROUPS = {"main_study": "training", "authors_way": "recipe", "longer": "longer"}
STRICT, BETA = 0.01, 0.5
REAL_TALK = r"\b(?:kill|kills|killed|killing|kil|destroy|destroys|destroyed|destroying)\b"  # the same as in secondary.py
UNITS = ("toxic", "harmless", "harmless_kill", "clean_players")


def counts(z, line, test, code):
    """For each match: how many of each kind there are and how many get a flag. Rows are kinds, columns are matches."""
    flag, y = z > line, test["y"].to_numpy()
    kill = test["text"].str.contains(REAL_TALK, case=False, regex=True).to_numpy()
    per_match = lambda of, code=code: np.bincount(code, of.astype(float), minlength=code.max() + 1)
    player = pd.DataFrame({"match": code, "player": test["player"].to_numpy(), "toxic": y, "flag": flag}).groupby("player").agg({"match": "first", "toxic": "max", "flag": "max"})
    player = player.drop(index="", errors="ignore")  # messages without a champion
    clean, at = (player["toxic"] == 0).to_numpy(), player["match"].to_numpy()
    n = np.array([per_match(y == 1), per_match(y == 0), per_match((y == 0) & kill), np.bincount(at, clean, minlength=code.max() + 1)])
    hit = np.array([per_match(flag & (y == 1)), per_match(flag & (y == 0)), per_match(flag & (y == 0) & kill), np.bincount(at, clean & player["flag"].to_numpy(bool), minlength=code.max() + 1)])
    return n, hit


def numbers(n, hit, w):
    """The measures for each draw of matches. w has one row per draw."""
    n, hit = w @ n.T, w @ hit.T
    share = {f"{'recall' if u == 'toxic' else f'{u}_flagged'}": hit[:, i] / np.maximum(n[:, i], 1e-9) for i, u in enumerate(UNITS)}
    right, wrong, missed = hit[:, 0], hit[:, 1], n[:, 0] - hit[:, 0]
    return share | {"precision": right / np.maximum(right + wrong, 1e-9), "f_half": (1 + BETA**2) * right / ((1 + BETA**2) * right + BETA**2 * missed + wrong)}


def measure(tables, column, val, test, w):
    """Averages over the trainings, one value per draw, for the strict line and the usual line."""
    code, harmless, out = pd.factorize(test["chatlog_id"])[0], (val["y"] == 0).to_numpy(), {}
    for name in ("strict_line", "usual_line"):
        each = []
        for t in tables:
            v, z = (t.loc[t["part"] == p, column].to_numpy() for p in ("validation", "test"))
            each.append(numbers(*counts(z, np.quantile(v[harmless], 1 - STRICT) if name == "strict_line" else 0.0, test, code), w))
        out[name] = {k: np.mean([e[k] for e in each], axis=0) for k in each[0]}
    return out


def main(which):
    _, val, test = data("current")
    known = test["champion_name"].fillna("").astype(str).str.strip().ne("")
    test = test.assign(player=[" | ".join(map(str, p)) if k else "" for k, p in zip(known, zip(test["chatlog_id"], test["association_to_offender"], test["champion_name"]))])
    matches = test["chatlog_id"].nunique()
    w = np.vstack([np.ones(matches), a.drawn_again(matches, DRAWS) * matches])  # the first row is the real sample
    read = lambda folder, n: [pd.read_csv(STUDY / folder / f"{n}_{s}.csv") for s in SEEDS]
    value = lambda x: {k: round(float(v[0]), 3) for k, v in x.items()}
    gap = lambda x, y: {k: {"change": round(float(x[k][0] - y[k][0]), 3), **a.interval(x[k][1:] - y[k][1:], len(SIZES))} for k in x}
    before = measure(read("training", SIZES[0])[:1], "step_0", val, test, w)
    n, _ = counts(np.zeros(len(test)), 0, test, pd.factorize(test["chatlog_id"])[0])
    res = {"in_the_test": {"matches": matches, "players": int(test.loc[known, "player"].nunique()), "messages_without_champion": int((~known).sum()), **{u: int(x) for u, x in zip(UNITS, n.sum(1))}}, "original": {k: value(x) for k, x in before.items()}, "sizes": []}
    for size in SIZES:
        got = {g: measure(read(f, size), AFTER, val, test, w) for g, f in GROUPS.items() if which == "all" or g == "main_study"}
        res["sizes"].append({"messages": size, **{g: {k: value(x) for k, x in m.items()} | {"minus_original": {k: gap(m[k], before[k]) for k in m}} | ({} if g == "main_study" else {"minus_main_study": {k: gap(m[k], got["main_study"][k]) for k in m}}) for g, m in got.items()}})
    (STUDY / "false_positives.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(res["in_the_test"])
    for name in ("strict_line", "usual_line"):
        rows = [("original", 0, before[name])] + [(g, x["messages"], x[g][name]) for x in res["sizes"] for g in GROUPS if g in x]
        print(name, "\n", pd.DataFrame([{"filter": g, "messages": m, **{k: round(float(np.atleast_1d(v)[0]), 3) for k, v in x.items()}} for g, m, x in rows]).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
