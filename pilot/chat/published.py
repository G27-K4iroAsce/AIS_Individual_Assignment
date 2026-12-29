"""The filter published by the authors of the League data, measured like our own. Only a comparison.

It never enters the three answers of the plan and is not a point of the curve: it has another output, another
number of steps, and it learned from messages of every match, also the ones of our test.

"league": how good is it on League chat? 87% of our test messages were in its training, as the same message or the
same text. So the messages are divided into seen and new, and only the new ones are used to compare it with our
filters, which saw none of them. It keeps two small advantages there: it learned from other messages of the same
matches, and its best version was chosen on a test that has these messages.
"practice" and "study": the same sentences and the same measures as our filters. Nobody trained on these sentences.
Run "study" only after "amount.py score study". It stops if the sentences are not the ones that were scored there.

Usage: uv run python pilot/chat/published.py league|practice|study
Writes results/pilot/chat/published_league.json, published_practice.json or results/study/published.json. With the 30 trainings of the study,
"league" writes results/study/published_league.json, so that the numbers of the rehearsal are not lost.
"""
import json
import sys

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import confusion_matrix, roc_auc_score

import amount as a
from analyse import OUT, RAW, ROOT, norm, read
from explain import Filter
from retrain import data

LINE = float(np.log(0.58 / 0.42))  # the alarm line that the authors chose, 0.58, as log-odds
LAST = f"step_{a.STEPS}"


def ours():
    """Scores of the test messages by our filters with all the chat: tonight's trainings, or the rehearsal before that."""
    files = sorted(a.TRAINED.glob("7981_?.csv")) or [OUT / "amount/7981_0.csv"]
    return [f.relative_to(ROOT).as_posix() for f in files], [pd.read_csv(f).query("part == 'test'").sort_values("row") for f in files]


def league():
    train = read(RAW / "2_16000_chatlogs_english_only_train_split.csv", sep=None, engine="python", encoding="utf-8-sig")
    test = data("current")[2]
    row, text = test["id"].astype(str).isin(set(train["id"].astype(str))).to_numpy(), test["key"].isin(set(train["message"].map(norm))).to_numpy()
    files, own = ours()
    y, match, theirs = test["y"].to_numpy(), pd.factorize(test["chatlog_id"])[0], Filter("lol").logit(test["text"].tolist())
    auc = lambda z, m, w=None: roc_auc_score(y[m], z[m], sample_weight=None if w is None else w[m])
    mean_own = lambda m, w=None: float(np.mean([auc(t[LAST].to_numpy(), m, w) for t in own]))
    res = {"test_messages": len(test), "same_message_in_their_training": int(row.sum()), "only_the_same_text": int((text & ~row).sum()), "our_filters": files, "auc": {}}
    for name, m in {"all": np.ones(len(y), bool), "seen by theirs": row | text, "new for both": ~(row | text)}.items():
        draws = [w[match] + 1e-12 for w in a.drawn_again(match.max() + 1, 2000)]  # whole matches are drawn again
        gap = [auc(theirs, m, w) - mean_own(m, w) for w in draws]
        res["auc"][name] = {"messages": int(m.sum()), "toxic": int(y[m].sum()), "original": round(auc(own[0]["step_0"].to_numpy(), m), 3), "published": round(auc(theirs, m), 3), "ours": round(mean_own(m), 3),
                            "published_minus_ours_95": [round(float(np.quantile(gap, q)), 3) for q in (0.025, 0.975)]}
    # Is the downloaded filter the one of Table 3 of the paper (random split)? It must give the same table on their test.
    p = read(OUT / "predictions_lol.csv")
    truth, flag = p["label"].astype(int) == 1, p["logit"].astype(float) >= LINE
    tn, fp, fn, tp = confusion_matrix(truth, flag).ravel()
    res["on_their_own_test"] = {"accuracy": round((tp + tn) / len(p), 4), "precision": round(tp / (tp + fp), 4), "recall": round(tp / (tp + fn), 4), "f1": round(2 * tp / (2 * tp + fp + fn), 4)}
    return res


def pairs():
    if a.all_problems():
        raise SystemExit("\n".join(a.all_problems()))
    if a.SET == "study":
        before = {json.loads(f.read_text(encoding="utf-8"))["sentences"] for f in (ROOT / "results/study/kept").glob("*_*.json")}
        if before != {a.fingerprint()}:
            raise SystemExit("score these sentences with our filters first (amount.py score study), and do not change them after")
    d = a.sentences()
    texts, table = [t for x in d.values() for t in x["text"]], pd.concat([pd.DataFrame({"part": k, "row": range(len(x))}) for k, x in d.items()], ignore_index=True)
    # The same columns as our trainings: "step_0" is the original filter, the last step is the published one.
    t = table.assign(step_0=Filter("base").logit(texts), **{LAST: Filter("lol").logit(texts)})
    column = lambda part, c: t.loc[t["part"] == part, c].to_numpy()
    res = {"sentences": a.fingerprint(), "pairs": int(d[a.SET]["group"].nunique()),
           "auc_threats": {part: {n: round(a.threat_auc(d[part], column(part, c)), 3) for n, c in (("original", "step_0"), ("published", LAST))} for part in (a.SET, "harmless_verb", "differing_words")},
           "threat_change": a.threat_change([t], a.SET, 1), "threat_change_minus_harmless_verb": a.threat_change([t], a.SET, 1, minus="harmless_verb"), "read_together": a.read_together([t], 1),
           "flagged": {}}
    for part in [a.SET] + ["hidden"] * ("hidden" in d):
        for n, c, line in (("original at 0.5", "step_0", 0.0), ("published at 0.58", LAST, LINE)):
            res["flagged"][f"{part}, {n}"] = {m: f"{int((column(part, c)[(d[part]['meaning'] == m).to_numpy()] >= line).sum())} of {int((d[part]['meaning'] == m).sum())}" for m in ("game", "real")}
    return res


if __name__ == "__main__":
    torch.set_num_threads(5)
    what = sys.argv[1]
    res = {"league": league, "practice": pairs, "study": pairs}[what]()
    study = what == "study" or (what == "league" and any(a.TRAINED.glob("7981_?.csv")))
    out = ROOT / "results/study" / ("published.json" if what == "study" else "published_league.json") if study else OUT / f"published_{what}.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
