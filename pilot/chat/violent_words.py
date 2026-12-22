"""Pilot: how often do violent words appear in the training messages, and with which label?

If almost none is toxic, the League data cannot teach the second meaning of "kill". The question
is then whether the filter's earlier knowledge of threats survives the training.

Usage: uv run python pilot/chat/violent_words.py, writes results/pilot/chat/violent_words.json
"""
import json
import re

from analyse import OUT
from retrain import data

WORDS = {"kill": r"kill(?:s|ed|ing)?", "die or dead": r"die[sd]?|dying|dead", "destroy": r"destroy(?:s|ed|ing)?", "murder": r"murder(?:s|ed|ing)?", "shoot": r"shoot(?:s|ing)?|shot",
         "slap, punch, hit": r"(?:slap|punch|hit)(?:s|ed|ped|ting|ping|ing)?", "hang": r"hang", "kill yourself or kys": r"kill (?:your|ur|yo) ?self|kys"}
fit = data("current")[0]
text = fit["text"].str.lower()
res = {"messages": len(fit), "toxic": int(fit["y"].sum()), "words": {}}
for name, pattern in WORDS.items():
    hit = text.str.contains(rf"\b(?:{pattern})\b", regex=True)
    res["words"][name] = {"messages": int(hit.sum()), "toxic": int(fit.loc[hit, "y"].sum())}
    if hit.any() and name in ("kill", "kill yourself or kys"):
        print(name, "| toxic examples:", fit.loc[hit & (fit["y"] == 1), "text"].head(12).tolist())
(OUT / "violent_words.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
