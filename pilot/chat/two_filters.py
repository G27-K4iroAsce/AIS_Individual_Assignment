"""ADDED AFTER THE RESULTS: what if a studio uses the original filter and the trained one together?

The rule is in docs/experiment-plan.md ("Two filters together"), written before these numbers were seen. A message is flagged if one
of the two filters passes its own line. Both lines let the same share of the harmless validation messages pass, chosen so that the
two filters together let 5% (or 1%) pass, like one filter alone. For that, each score is changed to its place among the harmless
validation messages (0 to 1), and a message gets the higher of its two places.
Whole pairs, test matches and validation matches are drawn again for the intervals. It only reads saved scores.

Usage: uv run python pilot/chat/two_filters.py study
Writes results/study/two_filters.json.
"""
import json

import numpy as np
import pandas as pd

import amount as a
from retrain import data
from tradeoff import SEEDS, SIZES, STUDY, draws, lines, share

KINDS, BOTH = ("threats", "game_sentences", "toxic", "harmless"), (0.05, 0.01)


def main():
    _, val, test = data("current")
    y, quiet, d = test["y"].to_numpy(), (val["y"] == 0).to_numpy(), a.pairs().reset_index(drop=True)
    match, val_match, pair = pd.factorize(test["chatlog_id"])[0], pd.factorize(val["chatlog_id"])[0][quiet], pd.factorize(d["group"])[0]
    real = (d["meaning"] == "real").to_numpy()
    codes = {"threats": pair[real], "game_sentences": pair[~real], "toxic": match[y == 1], "harmless": match[y == 0]}
    w_match, w_pair, w_val = draws(match.max() + 1, 0), draws(pair.max() + 1, 1), draws(val["chatlog_id"].nunique(), 2)
    w = {"threats": w_pair, "game_sentences": w_pair, "toxic": w_match, "harmless": w_match}
    table = pd.read_csv(STUDY / "all_scores.csv").set_index(["messages", "seed", "pair", "target", "meaning"])["toxic"]

    def places(n, s):
        """The place of each score among the harmless validation messages of the same filter, from 0 to 1."""
        t, column = pd.read_csv(STUDY / f"training/{n or 1000}_{s}.csv"), f"step_{a.STEPS}" if n else "step_0"
        chat = {p: t.loc[t["part"] == p, column].to_numpy() for p in ("validation", "test")}
        z = np.array([table[(n, s, int(g), who, m)] for g, who, m in zip(d["group"], d["target"], d["meaning"])])
        order = np.sort(chat["validation"][quiet])
        place = lambda x: np.searchsorted(order, x, side="right") / len(order)
        return {"validation": place(chat["validation"][quiet]), "toxic": place(chat["test"][y == 1]), "harmless": place(chat["test"][y == 0]), "threats": place(z[real]), "game_sentences": place(z[~real])}

    def flagged(filters):
        """For each line: the share of each kind that is flagged, average of the trainings, one value per draw."""
        at = [lines(f["validation"], val_match, w_val) for f in filters]
        return {p: {k: np.mean([share(f[k], x[p], codes[k], w[k]) for f, x in zip(filters, at)], axis=0) for k in KINDS} for p in BOTH}

    r = lambda x: round(float(x), 3)
    gap = lambda x, z: {"change": r(x[0] - z[0]), "interval_95": [r(q) for q in np.quantile(x[1:] - z[1:], (0.025, 0.975))]}
    first = places(0, 0)
    before, res = flagged([first]), {"original": {}, "sizes": []}
    res["original"] = {str(p): {k: r(v[0]) for k, v in x.items()} for p, x in before.items()}
    for n in SIZES:
        alone = [places(n, s) for s in SEEDS]
        after, two = flagged(alone), flagged([{k: np.maximum(first[k], f[k]) for k in f} for f in alone])
        res["sizes"].append({"messages": n, "lines": {str(p): {"trained": {k: r(v[0]) for k, v in after[p].items()}, "both": {k: r(v[0]) for k, v in two[p].items()},
                             "both_minus_trained": {k: gap(two[p][k], after[p][k]) for k in KINDS}, "both_minus_original": {k: gap(two[p][k], before[p][k]) for k in KINDS}} for p in BOTH}})
    (STUDY / "two_filters.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for p in map(str, BOTH):
        print(f"\nTogether they let {p} of the harmless validation messages pass\noriginal", res["original"][p])
        for x in res["sizes"]:
            l = x["lines"][p]
            print(x["messages"], "trained", l["trained"], "both", l["both"], "| threats against trained", l["both_minus_trained"]["threats"], "| toxic against original", l["both_minus_original"]["toxic"], "| toxic against trained", l["both_minus_trained"]["toxic"])


if __name__ == "__main__":
    main()
