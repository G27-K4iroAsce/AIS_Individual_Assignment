"""Scores that the secondary analyses need and the main table does not have: every pair that was written (also the ones that
left the test) in both versions, and Toxic-BERT's own output "threat" next to "toxic". Read by every kept filter.

Run it only after "amount.py score study". It never changes the main results.
Usage: uv run python pilot/chat/all_scores.py study
Writes results/study/all_scores.csv: one row per sentence and filter, in log-odds. "read" says if people labelled that version.
"""
import json
import sys

import pandas as pd
import torch

import amount as a
from explain import Filter
from my_pairs import fingerprints, hidden, read

CHAT, OUT = a.ROOT / "data/chat", a.ROOT / "results/study/all_scores.csv"
THREAT = 3  # Toxic-BERT's outputs: toxic, severe toxic, obscene, threat, insult, identity hate


def every_sentence():
    """One row per sentence: pair, target, meaning, hidden, read, text."""
    mine, other = read(CHAT / "to_write.csv").assign(read=True), read(CHAT / "other_versions.csv").assign(read=False, note="")
    d = pd.concat([mine, other[mine.columns]], ignore_index=True)
    d["hidden"] = hidden(d)
    return pd.concat([d[["pair", "about", "hidden", "read"]].assign(meaning=m, text=d[m]) for m in ("game", "real")], ignore_index=True).rename(columns={"about": "target"})


def main():
    scored = {json.loads(f.read_text(encoding="utf-8")).get("sentences") for f in (a.ROOT / "results/study/kept").glob("*_*.json")}
    if len(list((a.ROOT / "results/study/kept").glob("*_*.json"))) != 30:
        sys.exit("not all the 30 trainings are scored yet")
    if a.SET != "study" or scored != {a.fingerprint()}:
        sys.exit("run \"amount.py score study\" first, and do not change the author's sentences after it")
    now = fingerprints()
    if any(now[n] != code for n, code in json.loads((CHAT / "fixed_files.json").read_text(encoding="utf-8")).items()):
        sys.exit("a file of messages changed after the final table was made")
    d, rows = every_sentence(), []
    for name in ["base"] + sorted((f.name for f in a.KEPT.glob("*_*")), key=lambda x: tuple(map(int, x.split("_")))):
        flt = Filter(name if name == "base" else f"own/kept/{name}")
        n, seed = (0, 0) if name == "base" else map(int, name.split("_"))
        rows.append(d.assign(messages=n, seed=seed, toxic=flt.logit(list(d["text"])).round(4), threat=flt.logit(list(d["text"]), label=THREAT).round(4)))
        print(name, "done", flush=True)
    pd.concat(rows).drop(columns="text").to_csv(OUT, index=False)


if __name__ == "__main__":
    torch.set_num_threads(5)
    main()
