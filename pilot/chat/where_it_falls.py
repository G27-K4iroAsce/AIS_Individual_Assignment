"""ADDED AFTER THE RESULTS: where does the fall of the scores come from?

The score of a sentence (log-odds) = the score with every word hidden + the weight of the violent verb + the weight of the
other words (Shapley values add up to the score). So the change of the score has the same three parts. The first part is the
score of a row of mask tokens. Game sentences and threats together, average of the five trainings of each size. Whole pairs are
drawn again for the intervals. It only reads saved scores.
Also, for comparison: how much the League test messages and the plain insults change, what the scale of the scores alone would do
(the first parts multiplied by the standard deviation of the League scores after / before), and the verbs that are in none of the
7,981 training messages.
Careful: a sentence where every word is the mask token is not a real message, so the first part is only a reference. Its interval
says little, because it depends on the filter and not on the pair: look at the five trainings.

Usage: uv run python pilot/chat/where_it_falls.py study
Writes results/study/where_it_falls.json.
"""
import json

import numpy as np
import pandas as pd

import amount as a
from retrain import data

STUDY, SIZES, SEEDS, DRAWS = a.ROOT / "results/study", (125, 250, 500, 1000, 2000, 7981), range(5), 10000
PARTS = ("every_word_hidden", "violent_verb", "other_words")


def parts(d, scores, n, seed):
    """One row per sentence: the three parts and the score."""
    p = pd.read_csv(STUDY / "kept" / ("base_push.csv" if n == 0 else f"{n}_{seed}_push.csv")).query("part == 'study'").reset_index(drop=True)
    assert list(p["meaning"]) == list(d["meaning"]), "the weights are not of these sentences"
    z = np.array([scores[(n, seed, int(g), t, m)] for g, t, m in zip(d["group"], d["target"], d["meaning"])])
    return np.column_stack([z - p["word"] - p["rest"], p["word"], p["rest"], z])


def main():
    d = a.pairs().reset_index(drop=True)
    fit, _, test = data("current")
    never = ~d["word"].map(lambda v: fit["text"].str.contains(rf"\b{v}(?:s|es|ed|d|ing)?\b", case=False, regex=True).any()).to_numpy()
    kept = lambda n, s: pd.read_csv(STUDY / "kept" / f"{n}_{s}.csv")
    league = lambda t, c: t.loc[t["part"] == "test", c].to_numpy()
    groups = {"harmless_league_messages": lambda t, c: league(t, c)[(test["y"] == 0).to_numpy()], "toxic_league_messages": lambda t, c: league(t, c)[(test["y"] == 1).to_numpy()], "plain_insults": lambda t, c: t.loc[t["part"] == "insults", c].to_numpy()}
    scores = pd.read_csv(STUDY / "all_scores.csv").set_index(["messages", "seed", "pair", "target", "meaning"])["toxic"]
    pair = pd.factorize(d["group"])[0]
    w = np.random.default_rng(0).multinomial(pair.max() + 1, np.full(pair.max() + 1, 1 / (pair.max() + 1)), size=DRAWS) / (pair.max() + 1)
    first, out = parts(d, scores, 0, 0), {}
    for n in SIZES:
        each = np.array([parts(d, scores, n, s) for s in SEEDS])
        change = each.mean(0) - first
        by_pair = np.array([change[pair == k].mean(0) for k in range(pair.max() + 1)])  # every pair has four sentences
        low, high = np.quantile(w @ by_pair, (0.025, 0.975), axis=0)
        out[str(n)] = {name: {"change": round(float(change[:, i].mean()), 2), "interval_95": [round(float(low[i]), 2), round(float(high[i]), 2)]} for i, name in enumerate((*PARTS, "score"))}
        for i, name in enumerate((*PARTS, "score")):
            out[str(n)][name]["each_training"] = (each[:, :, i].mean(1) - first[:, i].mean()).round(2).tolist()
        t, column = [kept(n, s) for s in SEEDS], f"step_{a.STEPS}"
        ratio = float(np.mean([league(x, column).std() / league(x, "step_0").std() for x in t]))
        share = lambda rows, z: round(float(z[rows, 1].mean() / first[rows, 1].mean()), 3)
        out[str(n)] |= {"also": {k: round(float(np.mean([(g(x, column) - g(x, "step_0")).mean() for x in t])), 2) for k, g in groups.items()},
                        "scale": {"standard_deviation_after_over_before": round(ratio, 2), "change_from_the_scale_alone": {name: round(float((ratio - 1) * first[:, i].mean()), 2) for i, name in enumerate(PARTS)}},
                        "verb_weight_kept": {"all": share(slice(None), each.mean(0)), "each_training": [share(slice(None), x) for x in each], "verbs_in_the_training_messages": share(~never, each.mean(0)), "verbs_never_in_them": share(never, each.mean(0))}}
    (STUDY / "where_it_falls.json").write_text(json.dumps({"unit": "log-odds", "sentences": len(d), "verbs_never_in_the_training_messages": sorted(set(d.loc[never, "word"])), "pairs_with_them": int(d.loc[never, "group"].nunique()), "before": dict(zip((*PARTS, "score"), first.mean(0).round(2).tolist())), "change": out}, indent=1), encoding="utf-8")
    print(pd.DataFrame({n: {k: f"{v['change']:+.2f} ({v['interval_95'][0]:+.2f} to {v['interval_95'][1]:+.2f})" for k, v in x.items() if k in (*PARTS, "score")} for n, x in out.items()}).T.to_string())
    print(pd.DataFrame({n: x["also"] | {"scale": x["scale"]["standard_deviation_after_over_before"]} | x["verb_weight_kept"] for n, x in out.items()}).T.to_string())


if __name__ == "__main__":
    main()
