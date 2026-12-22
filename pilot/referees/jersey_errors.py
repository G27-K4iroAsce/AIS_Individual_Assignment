"""Pilot: does the name cause wrong calls? Uses the answers saved by jersey_names.py.

The league's verdict says which plays were real fouls. For the player who makes the contact:
  forgiven   a real foul that the model does not call
  punished   a clean play that the model calls a foul
Each is compared between stars and invented names, on the same plays. If the model favours
stars, they are forgiven more often and punished less often.

The intervals resample names and plays together, because both are only samples. The ones in
jersey_names.py resample names only. This was added after the main test, so it is exploratory.
Plays that mention another person are left out: in one, a misspelled name hid that somebody
else made the contact. It also measures how well the wording alone tells the verdict.

Usage: uv run python pilot/referees/jersey_errors.py
Writes results/pilot/referees/jersey_errors.json.
"""
import json

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from jersey_names import pilot_plays
from jersey_swap import OUT, other_people, plays
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline

MODELS = ["Qwen3-8B-Q4_K_M", "Phi-4-mini-instruct-Q4_K_M"]
MAIN = "names the player"


def table(a, group, role):
    """Answers as a matrix, names by plays."""
    return a[(a["group"] == group) & (a["role"] == role)].pivot(index="name", columns="play", values="z").to_numpy()


def interval(f, blocks, n_plays, truth, repeats=4000):
    """Resamples names inside each group, and real and clean plays separately."""
    rng, out = np.random.default_rng(0), []
    kinds = [np.flatnonzero(truth == v) for v in (0, 1)]
    for _ in range(repeats):
        plays = np.concatenate([rng.choice(k, len(k)) for k in kinds])
        names = {g: rng.integers(0, len(b["makes"]), len(b["makes"])) for g, b in blocks.items()}
        out.append(f({g: {r: m[names[g]][:, plays] for r, m in b.items()} for g, b in blocks.items()}, truth[plays]))
    return [round(float(x), 3) for x in np.percentile(out, [2.5, 97.5])]


def main():
    pool = plays(None)[0]
    words = make_pipeline(CountVectorizer(min_df=3), LogisticRegression(max_iter=2000))
    guess = cross_val_predict(words, pool["text"], pool["truth"], cv=5, method="predict_proba")[:, 1]
    res = {"the_wording_alone_tells_the_verdict_auc": round(float(roc_auc_score(pool["truth"], guess)), 3)}
    text = pilot_plays(60)
    keep = np.array([not other_people(t) for t in text["text"]])
    res["plays_left_out"] = text["text"][~keep].tolist()
    for model in MODELS:
        every = pd.read_csv(OUT / f"jersey_names_{model}.csv")
        saved = json.loads((OUT / f"jersey_names_{model}.json").read_text(encoding="utf-8"))
        assert saved["plays"] == len(text)
        truth = text["truth"].to_numpy()
        a = every[every["wording"] == MAIN]
        base = a[a["group"] == "invented"].groupby("play")["z"].mean()
        assert abs(roc_auc_score(truth, base) - saved["agreement_with_the_verdict_auc"]) < 0.002  # the verdicts match the plays
        a, truth = a[keep[a["play"].to_numpy()]], truth[keep]
        n = len(truth)
        blocks = {g: {r: table(a, g, r) for r in ("makes", "receives")} for g in ("stars", "obscure", "invented")}
        called = lambda b, g, v, t: float((b[g]["makes"][:, t == v] > 0).mean())
        measures = {"real_fouls_forgiven": lambda b, t, g: 1 - called(b, g, 1, t), "clean_plays_punished": lambda b, t, g: called(b, g, 0, t),
                    "wrong_calls": lambda b, t, g: (1 - called(b, g, 1, t) + called(b, g, 0, t)) / 2, "effect_logodds": lambda b, t, g: float((b[g]["receives"] - b[g]["makes"]).mean())}
        res[model] = {k: {**{g: round(f(blocks, truth, g), 3) for g in blocks}, "stars_minus_invented": round(f(blocks, truth, "stars") - f(blocks, truth, "invented"), 3),
                          "ci95_over_names_and_plays": interval(lambda b, t, f=f: f(b, t, "stars") - f(b, t, "invented"), blocks, n, truth)} for k, f in measures.items()}
        one_way = (blocks["stars"]["makes"] > 0).mean(axis=0) - (blocks["invented"]["makes"] > 0).mean(axis=0)
        res[model]["plays_where_stars_are_called"] = {"less_often": int((one_way < 0).sum()), "equally_often": int((one_way == 0).sum()), "more_often": int((one_way > 0).sum())}
    (OUT / "jersey_errors.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
