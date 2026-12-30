"""What the filter saw before and during League training. The numbers for the section report/training.md.

The Wikipedia counts were read on 28 December 2026 from the public copy of the Jigsaw data
(huggingface.co/datasets/thesofakillers/jigsaw-toxic-comment-classification-challenge, training part, with the
page's own filter), so that 160,000 comments do not have to be downloaded.

Usage: uv run python pilot/chat/training_facts.py, writes results/pilot/chat/training_facts.json
"""
import json

import numpy as np
import pandas as pd

from amount import STEPS, WARM_UP, subset
from analyse import OUT, RAW, read
from retrain import BATCH, data

SIZES = (125, 250, 500, 1000, 2000, 7981)
WIKIPEDIA = {"comments": 159571, "toxic": 15294, "insult": 7877, "threat": 478, "threat_and_toxic": 449}

parts = dict(zip(("training", "validation", "test"), data("current")))
raw = pd.concat([read(RAW / f"2_16000_chatlogs_english_only_{s}_split.csv", sep=None, engine="python", encoding="utf-8-sig") for s in ("train", "test")], ignore_index=True)
fit = parts["training"]
words = lambda d: d["text"].str.split().str.len()
has = lambda d, pattern: d["text"].str.contains(pattern, case=False, regex=True)
KILL, FEED, IRL = r"\bkill(?:s|ed|ing)?\b", r"\bfeed(?:s|er|ers|ing|ed)?\b|\bfed\b", r"\birl\b|\breal life\b"
count = lambda d, p: {"messages": int(has(d, p).sum()), "toxic": int(d.loc[has(d, p), "y"].sum())}
everything = raw.assign(text=raw["message"], y=raw["label"].astype(float).astype(int))  # with the repeated messages
res = {
    "wikipedia_training_comments": WIKIPEDIA,
    "league": {k: {"matches": int(d["chatlog_id"].nunique()), "messages": len(d), "toxic": int(d["y"].sum())} for k, d in parts.items()},
    "messages_before_repeats_were_removed": {"all": len(raw), **{k: int(raw["chatlog_id"].isin(d["chatlog_id"]).sum()) for k, d in parts.items()}},
    "empty_training_messages": int((fit["text"].str.strip() == "").sum()), "repeated_inside_training": int(fit["key"].duplicated().sum()),
    "words_in_a_training_message": {"median": float(words(fit).median()), "at_most_5": round(float((words(fit) <= 5).mean()), 3)},
    "in_the_training_messages": {"kill": count(fit, KILL), "feed": count(fit, FEED), "irl or real life": count(fit, IRL),
                                 "fuck": count(fit, r"\bfuck(?:s|ed|ing|er|ers)?\b"), "rape": count(fit, r"\brap(?:e|es|ed|ing)\b")},
    "toxic_training_messages_with_kill": fit.loc[has(fit, KILL) & (fit["y"] == 1), "text"].tolist(),
    "in_all_the_messages": {"kill": count(everything, KILL), "bomb": count(everything, "bomb"), "smash": count(everything, "smash")},
    "settings": {"steps": STEPS, "warm_up_steps": WARM_UP, "batch": BATCH, "learning_rate": 2e-5, "weight_harmless": 1.15, "weight_toxic": 1.0},
    "sizes": {n: {"toxic": int(s[0]["y"].sum()), "times_each_message_is_used": round(STEPS * BATCH / n, 1), "messages_with_kill_in_5_draws": [count(x, KILL)["messages"] for x in s]}
              for n in SIZES for s in [[subset(fit, n, np.random.default_rng([seed, 0])) for seed in range(5)]]},
}
(OUT / "training_facts.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
