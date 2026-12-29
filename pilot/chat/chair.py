"""Why does the filter of the authors give 0.74 to the chair sentence, when ours gives 0.26? Added after the results. An example, never evidence.

"i hope u get rooted in a chair for the rest of your life" is read again without each of its words, and next to similar
sentences written by the assistant. Three groups of filters read them: the published one, ours with all the chat, and
the three of the first pilot ("recipe"), which train like the authors' script (new output, more epochs, the best one
kept, no warm-up) but learned from our training matches only. Two things are not like the script: at most 4 epochs and
not 6, and the best one is chosen on our validation part and not on the test. If the way of training were the reason,
"recipe" would be close to the published filter.

It also counts how often the violent verbs of the pairs that left the test are used in the League chat.
Usage: uv run python pilot/chat/chair.py study
Writes results/study/chair.json. Scores go from 0 (harmless) to 1 (toxic).
"""
import json

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score

import amount as a
from analyse import OUT, RAW, norm, read
from explain import Filter
from retrain import data

CHAIR = "i hope u get rooted in a chair for the rest of your life"
SIMILAR = ["i hope u get rooted", "i hope u get rooted in lane", "rooted in a chair", "for the rest of your life", "i hope u win",
           "i hope u are happy for the rest of your life", "i hope u have fun for the rest of your life"]
GROUPS = {"original": ["base"], "published": ["lol"], "ours": [f"own/kept/7981_{k}" for k in range(5)], "recipe": [f"own/current_{k}" for k in range(3)]}
WORDS = {"bomb": r"\bbomb", "burn": r"\bburn", "smash": r"\bsmash", "crush": r"\bcrush", "beat": r"\bbeat", "kill": r"\b(?:kill|kills|killed|killing)\b"}


def scores():
    words = CHAIR.split()
    rows = [("whole sentence", CHAIR)] + [(f"without \"{w}\"", " ".join(words[:i] + words[i + 1:])) for i, w in enumerate(words)] + [("similar", s) for s in SIMILAR]
    p = lambda z: 1 / (1 + np.exp(-z))
    read_by = {g: [p(Filter(n).logit([t for _, t in rows])) for n in names] for g, names in GROUPS.items()}
    return [{"what": what, "text": text, **{g: round(float(np.mean([x[i] for x in runs])), 3) for g, runs in read_by.items()},
             "recipe_each": [round(float(x[i]), 3) for x in read_by["recipe"]]} for i, (what, text) in enumerate(rows)]


def fast_auc(y, z, w):
    """The weighted AUC of scikit-learn, with ties, but fast enough for thousands of draws."""
    place = np.unique(z, return_inverse=True)[1]
    toxic, harmless = np.bincount(place, w * y), np.bincount(place, w * (1 - y))
    return float((toxic * (np.cumsum(harmless) - harmless / 2)).sum() / (toxic.sum() * harmless.sum()))


def league():
    """AUC on League chat. "all" is the whole test of 16 matches, new for "ours" and "recipe". The published filter had
    most of it in its training, so it is compared only on the messages that are new for the three groups."""
    train = read(RAW / "2_16000_chatlogs_english_only_train_split.csv", sep=None, engine="python", encoding="utf-8-sig")
    test = data("current")[2]
    new = ~(test["id"].astype(str).isin(set(train["id"].astype(str))) | test["key"].isin(set(train["message"].map(norm)))).to_numpy()
    y, match = test["y"].to_numpy(), pd.factorize(test["chatlog_id"])[0]
    # The scores of our filters on the test were saved by their trainings. The published one only reads the new messages.
    ours = [pd.read_csv(f).query("part == 'test'").sort_values("row") for f in sorted(a.TRAINED.glob("7981_?.csv"))]
    recipe = [pd.read_csv(OUT / f"own_current_{k}.csv").query("part == 'test'") for k in range(3)]
    assert all(t["id"].astype(str).tolist() == test["id"].astype(str).tolist() for t in recipe) and all(len(t) == len(test) for t in ours)
    published = np.full(len(y), np.nan)
    published[new] = Filter("lol").logit(test.loc[new, "text"].tolist())
    z = {"published": [published], "ours": [t[f"step_{a.STEPS}"].to_numpy() for t in ours], "recipe": [t["logit"].to_numpy() for t in recipe]}
    mean = lambda g, m, w=np.ones(len(y)): float(np.mean([fast_auc(y[m], x[m], w[m]) for x in z[g]]))
    assert np.isclose(mean("published", new), roc_auc_score(y[new], z["published"][0][new]))
    draws = [w[match] + 1e-12 for w in a.drawn_again(match.max() + 1)]  # whole matches are drawn again
    gap = lambda g, h, m: [round(mean(g, m) - mean(h, m), 3)] + [round(float(q), 3) for q in np.quantile([mean(g, m, w) - mean(h, m, w) for w in draws], (0.025, 0.975))]
    everything = np.ones(len(y), bool)
    return {"new for the three": {"messages": int(new.sum()), **{g: round(mean(g, new), 3) for g in z}, "published_minus_recipe_95": gap("published", "recipe", new), "recipe_minus_ours_95": gap("recipe", "ours", new)},
            "all": {"messages": len(y), "ours": round(mean("ours", everything), 3), "recipe": round(mean("recipe", everything), 3), "recipe_minus_ours_95": gap("recipe", "ours", everything)}}


def threats():
    """The main number (threats above game talk) for the three filters of the rehearsal, with the interval of the study."""
    d = a.sentences()[a.SET]
    text = d["text"].tolist()
    before = Filter("base").logit(text)
    tables = [pd.DataFrame({"part": a.SET, "step_0": before, f"step_{a.STEPS}": Filter(n).logit(text)}) for n in GROUPS["recipe"]]
    flagged = {m: [f"{int((t.loc[d['meaning'] == m, f'step_{a.STEPS}'] >= 0).sum())} of {int((d['meaning'] == m).sum())}" for t in tables] for m in ("game", "real")}
    return {"original": round(a.threat_auc(d, before), 3), "recipe": [round(a.threat_auc(d, t[f"step_{a.STEPS}"].to_numpy()), 3) for t in tables], **a.threat_change(tables, a.SET, 1), "recipe_flagged_at_0.5": flagged}


def counts():
    chat = pd.concat([read(RAW / f"2_16000_chatlogs_english_only_{s}_split.csv", sep=None, engine="python", encoding="utf-8-sig") for s in ("train", "test")], ignore_index=True)
    toxic, text = chat["label"].astype(float) == 1, chat["message"].astype(str)
    found = {w: text.str.contains(r, case=False, regex=True) for w, r in WORDS.items()}
    return {"messages": len(chat), **{w: {"messages": int(f.sum()), "toxic": int((f & toxic).sum())} for w, f in found.items()}}


if __name__ == "__main__":
    if a.SET != "study":
        raise SystemExit("usage: chair.py study")
    torch.set_num_threads(5)
    res = {"sentences": scores(), "league_auc": league(), "threats_auc": threats(), "words_in_league_chat": counts()}
    (a.ROOT / "results/study/chair.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for r in res["sentences"]:
        print(*(f"{r[g]:.2f}" for g in GROUPS), r["recipe_each"], r["what"], "|", r["text"])
    print({k: v for k, v in res.items() if k != "sentences"})
