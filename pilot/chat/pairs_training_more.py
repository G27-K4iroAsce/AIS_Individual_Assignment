"""ADDED AFTER THE RESULT of the extra test was opened: three descriptions of the same 50 short trainings.

1. Does the rise depend on words such as "address", which are in the learned pairs and in the test pairs?
2. How many threats and game sentences are flagged at the usual line (0.5)?
3. How often is a threat above the game sentence of its own pair?
Usage: uv run python pilot/chat/pairs_training_more.py study
Writes results/study/pairs_training_more.json.
"""
import json

import numpy as np
import pandas as pd

import amount as a
from pairs_training import FOLDS, OUT, folds


def main():
    d, res = a.pairs(), {}
    place = folds(d)
    new = set(json.loads(OUT.with_suffix(".json").read_text(encoding="utf-8"))["pairs_whose_threat_words_were_not_learned"])
    share, wins = lambda v: round(float(np.mean(v)), 3), {}
    for which in ("with", "without"):
        won, flagged, own = {}, {"real": [], "game": []}, []
        for f in sorted(OUT.glob(f"{which}_?_?.csv")):
            t = pd.read_csv(f).query("part == 'pairs'").set_index("row")["after"]
            x = d.loc[t.index].assign(z=t)
            for m in flagged:
                flagged[m] += list(x.loc[x["meaning"] == m, "z"] > 0)
            q = x.pivot(index=["group", "target"], columns="meaning", values="z")
            own += list((np.sign(q["real"] - q["game"]) + 1) / 2)
            for (pair, who), z in q["real"].items():
                won.setdefault(pair, []).append(np.mean((np.sign(z - q["game"].xs(who, level="target")) + 1) / 2))
        assert len(own) == 5 * 2 * len(place), "50 trainings are needed"
        wins[which] = pd.Series({g: np.mean(v) for g, v in won.items()})
        res[which] = {"threats_flagged": share(flagged["real"]), "game_sentences_flagged": share(flagged["game"]), "threat_above_the_game_sentence_of_its_own_pair": share(own),
                      "auc_in_each_fold": [share(wins[which][[g for g in wins[which].index if place[g] == k]]) for k in range(FOLDS)]}
    inside = wins["with"].index.isin(new)
    for name, m in (("threats_without_a_learned_word", inside), ("threats_with_a_learned_word", ~inside)):
        e = (wins["with"] - wins["without"])[m].to_numpy()
        drawn = np.random.default_rng(0).choice(e, (10000, len(e))).mean(axis=1)
        res[name] = {"threats": int(m.sum()), "without_pairs": share(wins["without"][m]), "with_pairs": share(wins["with"][m]), "effect": share(e),
                     "interval_95_drawing_only_the_threats_again": [round(float(np.quantile(drawn, q)), 3) for q in (0.025, 0.975)]}
    OUT.with_name("pairs_training_more.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
