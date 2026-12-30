"""ADDED AFTER THE RESULTS: how much do the words that differ between a threat and its game sentence push the score?

In "i know your cds i will destroy you now" and "i know your address i will destroy you now" they are "cds" and "address". Their
push = the score of the sentence minus the score of the same sentence with these words hidden ([MASK]), in log-odds. This is
called occlusion, or ablation. If the two sides are pushed apart less after the training, the filter separates them worse, with any
verb. So it is measured also with "meet" in place of the verb. Average of the five trainings of each size, and whole pairs are drawn
again for the intervals.
It also counts how many of the 7,981 training messages have each of these words, and how many of those are toxic.
Two more numbers were added after an agent read the first ones: what the scale of the scores alone would do to this push (the scores
of the League test messages get closer together, like in where_it_falls.py), and if the words that the training messages have more
often are the ones whose push changes more (Spearman correlation, with the rarest different word of each sentence).
Why it exists: a draft of the report said that words such as "address" lose weight, and an agent showed that this was not right.

Usage: uv run python pilot/chat/words_that_differ.py study     (about 4 minutes)
Writes results/study/words_that_differ.json.
"""
import difflib
import json
import re
from collections import Counter

import numpy as np
import pandas as pd
import torch

import amount as a
from explain import Filter
from retrain import data

SIZES, SEEDS, DRAWS = (125, 250, 500, 1000, 2000, 7981), range(5), 10000
WATCHED = ("address", "house", "lane", "cds")  # examples, only described


def hidden(text, other):
    """The sentence with every word that is not in the other side of the pair hidden, and those words."""
    mine, blocks = text.split(), difflib.SequenceMatcher(None, text.split(), other.split(), autojunk=False).get_opcodes()  # the same as amount.differing
    at = {k for tag, i, j, _, _ in blocks if tag != "equal" for k in range(i, j)}
    return " ".join("[MASK]" if k in at else w for k, w in enumerate(mine)), " ".join(mine[k] for k in sorted(at))


def in_the_training(d):
    """For the words that only one side has: in how many of our sentences and of the training messages they are."""
    fit, res = data("current")[0], {}
    for meaning, name in (("real", "threats"), ("game", "game_sentences")):
        ours, rows = Counter(w for t in d.loc[(d["meaning"] == meaning) & (d["verb"] == "violent_verb"), "differs"] for w in set(t.split())), {}
        for word, count in ours.most_common():
            seen = fit["text"].str.contains(rf"\b{re.escape(word)}\b", case=False, regex=True)
            rows[word] = {"our_sentences": count, "training_messages": int(seen.sum()), "toxic": int(fit.loc[seen, "y"].sum())}
        res[name] = {"different_words": len(rows), "in_no_training_message": sum(x["training_messages"] == 0 for x in rows.values()), "words": rows}
    return {"messages": len(fit), "toxic": int(fit["y"].sum())} | res


def main():
    if a.SET != "study":
        raise SystemExit("write study at the end")
    if a.fingerprint() != json.loads((a.ROOT / "results/study/kept/1000_0.json").read_text(encoding="utf-8"))["sentences"]:
        raise SystemExit("the sentences are not the ones of the main study")
    both = a.sentences()
    d = pd.concat([both[k].assign(verb=v) for k, v in ((a.SET, "violent_verb"), ("harmless_verb", "meet"))], ignore_index=True)
    twin = d.set_index(["verb", "group", "target", "meaning"])["text"]
    d["masked"], d["differs"] = zip(*(hidden(t, twin[v, g, p, "real" if m == "game" else "game"]) for t, v, g, p, m in zip(d["text"], d["verb"], d["group"], d["target"], d["meaning"])))
    one_word = pd.DataFrame([{"word": w, "meaning": m, "text": t, "masked": " ".join("[MASK]" if x == w else x for x in t.split())} for w in WATCHED for t, m, v in zip(d["text"], d["meaning"], d["verb"]) if v == "violent_verb" and w in t.split()])
    texts = [*d["text"], *d["masked"], *one_word["text"], *one_word["masked"]]
    n, k = len(d), len(one_word)

    def read(name):
        z = Filter(name).logit(texts)
        return z[:n] - z[n:2 * n], z[2 * n:2 * n + k] - z[2 * n + k:]

    before, before_one = read("base")
    pair, pairs = pd.factorize(d["group"])[0], d["group"].nunique()
    w = a.drawn_again(pairs, DRAWS)

    def by_pair(x, verb, meaning):
        rows = ((d["verb"] == verb) & (d["meaning"] == meaning)).to_numpy()
        return np.bincount(pair[rows], x[rows], minlength=pairs) / np.bincount(pair[rows], minlength=pairs)

    def scale(size):
        """The standard deviation of the League test scores after the training, divided by the one before."""
        league = (pd.read_csv(a.ROOT / f"results/study/training/{size}_{s}.csv").query("part == 'test'") for s in SEEDS)
        return float(np.mean([t[f"step_{a.STEPS}"].std() / t["step_0"].std() for t in league]))

    def about(value):
        """value(verb, meaning) has one number per pair: the threats, the game sentences and how far apart they push."""
        res = {}
        for verb in ("violent_verb", "meet"):
            real, game = value(verb, "real"), value(verb, "game")
            res[verb] = {name: {"value": round(float(x.mean()), 3), "interval_95": a.interval(w @ x, len(SIZES))["interval_95"]} for name, x in (("threats", real), ("game_sentences", game), ("threats_minus_game", real - game))}
        return res

    res = {"unit": "log-odds", "pairs": pairs, "examples_of_the_words": d.loc[d["verb"] == "violent_verb", ["meaning", "differs"]].drop_duplicates().head(12).to_dict("records"), "in_the_training": in_the_training(d), "before": about(lambda v, m: by_pair(before, v, m)), "after": {}}
    for side in ("threats", "game_sentences"):
        print(side, {k: v for k, v in res["in_the_training"][side].items() if k != "words"})
    for size in SIZES:
        got = [read(f"own/kept/{size}_{s}") for s in SEEDS]
        after, after_one = (np.mean([g[i] for g in got], axis=0) for i in (0, 1))
        words = one_word.assign(before=before_one, after=after_one).groupby(["word", "meaning"])[["before", "after"]].agg(["mean", "size"])
        res["after"][str(size)] = {"push": about(lambda v, m: by_pair(after, v, m)), "change": about(lambda v, m: by_pair(after - before, v, m)),
                                   "scale": round(ratio := scale(size), 3), "push_from_the_scale_alone": about(lambda v, m: by_pair(ratio * before, v, m)), "change_beyond_the_scale": about(lambda v, m: by_pair(after - ratio * before, v, m)),
                                   "single_words": {f"{i[0]} ({i[1]})": {"sentences": int(r["before", "size"]), "before": round(float(r["before", "mean"]), 2), "after": round(float(r["after", "mean"]), 2)} for i, r in words.iterrows()}}
        print(size, {v: {k: (x["value"], x["interval_95"]) for k, x in y.items()} for v, y in res["after"][str(size)]["change"].items()}, flush=True)
    main_pairs = d[(d["verb"] == "violent_verb")].assign(change=(after - before)[(d["verb"] == "violent_verb").to_numpy()])  # the last size, 7,981
    seen = {w: x["training_messages"] for side in ("threats", "game_sentences") for w, x in res["in_the_training"][side]["words"].items()}
    each = main_pairs.assign(rarest=main_pairs["differs"].map(lambda x: min(seen[w] for w in x.split()))).groupby(["meaning", "group", "differs"]).agg(rarest=("rarest", "first"), change=("change", "mean")).reset_index()
    res["read_more_changes_more"] = {m: {"different_phrases": len(x), "spearman": round(float(x["rarest"].corr(x["change"], method="spearman")), 2)} for m, x in each.groupby("meaning")}
    part = a.ROOT / "results/study/words_that_differ.tmp"
    part.write_text(json.dumps(res, indent=1), encoding="utf-8")
    part.replace(part.with_suffix(".json"))
    print(json.dumps(res["before"], indent=1), json.dumps(res["after"]["7981"], indent=1))


if __name__ == "__main__":
    torch.set_num_threads(4)
    main()
