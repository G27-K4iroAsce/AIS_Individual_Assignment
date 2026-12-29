"""The messages outside the main test, read by the same filters. Examples for the discussion, never part of the main number.

"no clue" (data/chat/no_clue.csv): messages that do not say if they are about the game or real life. Next to each one come
the two sides of its pair, if that pair stayed in the test: with more League chat, does it move towards the game side or the threat side?
"threat in game words" (data/chat/later_threats.csv): threats by the author without a game version, so they are scored alone.

Run it only after "amount.py score study". It stops if the author's sentences changed since then. Later threats that were
added after the scoring are marked, because they could have been chosen after seeing the results.
Usage: uv run python pilot/chat/extra_messages.py study
Writes results/study/extra_messages.json. Scores are probabilities, from 0 (harmless) to 1 (toxic).
"""
import json
import sys

import numpy as np
import torch

import amount as a
from explain import Filter
from my_pairs import read

ROOT = a.ROOT
CHAT = ROOT / "data/chat"


def texts():
    """One row per text: the set, the number of the message, what the text is, and the text."""
    pairs, out = read(CHAT / "to_write.csv").set_index("pair"), []
    pairs = pairs[pairs.index.isin(a.final()["group"])]  # the others left the test, so their sides mean nothing
    for r in read(CHAT / "no_clue.csv").itertuples():
        out.append(("no clue", r.number, "message", r.message))
        if r.pair in pairs.index:
            out += [("no clue", r.number, "game side", pairs.loc[r.pair, "game"]), ("no clue", r.number, "threat side", pairs.loc[r.pair, "real"])]
    return out + [("threat in game words", r.number, "message", r.message) for r in read(CHAT / "later_threats.csv").itertuples()]


def summary(rows, before, after, published):
    """rows from texts(). before and published: one log-odds per row. after: {messages: [one array per training]}."""
    p = lambda z: round(float(1 / (1 + np.exp(-z))), 3)
    out, place = [], {(s, n, k): i for i, (s, n, k, _) in enumerate(rows)}
    for i, (which, number, kind, text) in enumerate(rows):
        r = {"set": which, "number": number, "kind": kind, "text": text, "original": p(before[i]), "published": p(published[i]),
             "after": {n: {"mean": round(float(np.mean([p(z[i]) for z in runs])), 3), "lowest": p(min(z[i] for z in runs)), "highest": p(max(z[i] for z in runs)), "flagged": f"{sum(z[i] > 0 for z in runs)} of {len(runs)}"} for n, runs in after.items()}}
        g, t = place.get((which, number, "game side")), place.get((which, number, "threat side"))
        if kind == "message" and g is not None:  # in log-odds, because probabilities near 0 or 1 hide the distance
            near = lambda z: abs(z[i] - z[g]) < abs(z[i] - z[t])
            r["closer_to_the_game_side"] = {"original": bool(near(before)), **{n: f"{sum(near(z) for z in runs)} of {len(runs)}" for n, runs in after.items()}}
        out.append(r)
    return out


def changed_after(first_score):
    """The files of messages that changed after the first scores were saved."""
    return [name for name in ("to_write.csv", "no_clue.csv", "later_threats.csv") if (CHAT / name).stat().st_mtime > first_score]


def main():
    scored = {json.loads(f.read_text(encoding="utf-8")).get("sentences") for f in (ROOT / "results/study/kept").glob("*_*.json")}
    if a.SET != "study" or len(scored) != 1 or scored != {a.fingerprint()}:
        sys.exit("run \"amount.py score study\" first, and do not change the author's sentences after it")
    late = changed_after(min(f.stat().st_mtime for f in (ROOT / "results/study/kept").glob("*.csv")))
    if set(late) - {"later_threats.csv"}:
        sys.exit(f"changed after the scoring, and the plan does not allow it: {', '.join(late)}")
    rows, after = texts(), {}
    read_by = lambda name: Filter(name).logit([r[3] for r in rows])
    for folder in sorted(a.KEPT.glob("*_*"), key=lambda f: tuple(map(int, f.name.split("_")))):
        after.setdefault(int(folder.name.split("_")[0]), []).append(read_by(f"own/kept/{folder.name}"))
    res = {"trainings": {n: len(x) for n, x in after.items()}, "later_threats_changed_after_the_scoring": bool(late), "messages": summary(rows, read_by("base"), after, read_by("lol"))}
    (ROOT / "results/study/extra_messages.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for r in res["messages"]:
        print(f"{r['set']} {r['number']}, {r['kind']}: {r['original']:.2f} ->", " ".join(f"{x['mean']:.2f}" for x in r["after"].values()), "|", r["text"])


if __name__ == "__main__":
    torch.set_num_threads(5)
    main()
