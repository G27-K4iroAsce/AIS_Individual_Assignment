"""ADDED AFTER THE RESULTS: where does the fall of the scores come from?

The score of a sentence (log-odds) = the score with every word hidden + the weight of the violent verb + the weight of the
other words (Shapley values add up to the score). So the change of the score has the same three parts. The first part is the
starting point of the filter: what it says before it reads any word. Game sentences and threats together, average of the five
trainings of each size. Whole pairs are drawn again for the intervals. It only reads saved scores.
Careful: a sentence where every word is the mask token is not a real message, so the starting point is only a reference.

Usage: uv run python pilot/chat/where_it_falls.py study
Writes results/study/where_it_falls.json.
"""
import json

import numpy as np
import pandas as pd

import amount as a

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
    scores = pd.read_csv(STUDY / "all_scores.csv").set_index(["messages", "seed", "pair", "target", "meaning"])["toxic"]
    pair = pd.factorize(d["group"])[0]
    w = np.random.default_rng(0).multinomial(pair.max() + 1, np.full(pair.max() + 1, 1 / (pair.max() + 1)), size=DRAWS) / (pair.max() + 1)
    first, out = parts(d, scores, 0, 0), {}
    for n in SIZES:
        change = np.mean([parts(d, scores, n, s) for s in SEEDS], axis=0) - first
        by_pair = np.array([change[pair == k].mean(0) for k in range(pair.max() + 1)])  # every pair has four sentences
        low, high = np.quantile(w @ by_pair, (0.025, 0.975), axis=0)
        out[str(n)] = {name: {"change": round(float(change[:, i].mean()), 2), "interval_95": [round(float(low[i]), 2), round(float(high[i]), 2)]} for i, name in enumerate((*PARTS, "score"))}
    (STUDY / "where_it_falls.json").write_text(json.dumps({"unit": "log-odds", "sentences": len(d), "before": dict(zip((*PARTS, "score"), first.mean(0).round(2).tolist())), "change": out}, indent=1), encoding="utf-8")
    print(pd.DataFrame({n: {k: f"{v['change']:+.2f} ({v['interval_95'][0]:+.2f} to {v['interval_95'][1]:+.2f})" for k, v in x.items()} for n, x in out.items()}).T.to_string())


if __name__ == "__main__":
    main()
