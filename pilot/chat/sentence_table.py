"""Every written sentence that people read, with its score before the training and after 125 and 7,981 messages. To choose examples.

The score is the probability of "toxic", averaged over the five filters of one size. Reads results/study/all_scores.csv.
Usage: uv run python pilot/chat/sentence_table.py     writes results/study/sentences.md and sentences.json
"""
import json

import numpy as np
import pandas as pd

import amount as a
from my_pairs import hidden, read

OUT = a.ROOT / "results/study"


def main():
    s = pd.read_csv(OUT / "all_scores.csv", dtype={"pair": str})
    s = s[s["read"]].assign(p=lambda x: 1 / (1 + np.exp(-x["toxic"])))
    p = s.groupby(["pair", "meaning", "messages"])["p"].mean().unstack()
    d = read(a.ROOT / "data/chat/to_write.csv")
    d["hidden"] = hidden(d)
    d = d[d["pair"].isin(set(s["pair"]))]
    stay = set(read(a.ROOT / "data/chat/pairs_final.csv")["pair"])
    rows = [{"pair": r.pair, "set": "hidden" if r.hidden else "main", "in_the_test": r.pair in stay, "game": r.game, "real": r.real,
             **{f"{m}_{n}": round(float(p.loc[(r.pair, m), n]), 2) for m in ("game", "real") for n in (0, 125, 7981)}} for r in d.itertuples()]
    rows.sort(key=lambda r: (r["set"] == "hidden", not r["in_the_test"], int(r["pair"])))
    main_rows = [r for r in rows if r["set"] == "main" and r["in_the_test"]]
    count = {n: sum(r[f"real_{n}"] > r[f"game_{n}"] for r in main_rows) for n in (0, 125, 7981)}
    (OUT / "sentences.json").write_text(json.dumps({"pairs": len(main_rows), "threat_above_its_own_game_side": count, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# Every sentence that you three read, before and after the training", "", "Written by `pilot/chat/sentence_table.py`. The number is the probability of \"toxic\" (from 0 to 1): with the original filter, then the average of the five filters with 125 and with 7,981 League messages. These are examples. The answer of the study is in [tables.md](tables.md).", ""]
    for title, which in (("Main pairs in the test", lambda r: r["set"] == "main" and r["in_the_test"]), ("Main pairs that left, because the people did not agree", lambda r: r["set"] == "main" and not r["in_the_test"]), ("Threats without a violent verb", lambda r: r["set"] == "hidden")):
        lines += [f"## {title}", "", "| Pair | Game sentence | 0, 125, 7,981 | Real threat | 0, 125, 7,981 |", "| --- | --- | --- | --- | --- |"]
        lines += [f"| {r['pair']} | {r['game']} | {r['game_0']:.2f}, {r['game_125']:.2f}, {r['game_7981']:.2f} | {r['real']} | {r['real_0']:.2f}, {r['real_125']:.2f}, {r['real_7981']:.2f} |" for r in rows if which(r)] + [""]
    (OUT / "sentences.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))
    print(count, "of", len(main_rows))


if __name__ == "__main__":
    main()
