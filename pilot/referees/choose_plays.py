"""Makes the list of plays to read by hand for idea 6, without names and without the verdict.

The descriptions pass the same word filter as the pilot. The 160 plays used in the pilot
are left out. Writes two files in data/plays/ (";" between columns, so that a Portuguese
Excel opens them):
  to_read.csv   descriptions in random order, with empty columns to fill in
  key.csv       the league's verdict for each number. Do not open it before you finish.
It never overwrites a list that already exists.

Usage: uv run python pilot/referees/choose_plays.py
"""
import pandas as pd

from jersey_swap import ROOT, plays

FOLDER = ROOT / "data/plays"
EACH = 200  # plays of each verdict


def halves(d, n):
    return pd.concat([d[d["truth"] == v].head(n) for v in (0, 1)])


def main():
    if (FOLDER / "to_read.csv").exists():
        raise SystemExit("data/plays/to_read.csv already exists. Move it first if you want a new list.")
    first = plays(100)[0]  # jersey_swap.py
    more = plays(400)[0]
    second = halves(more[~more["text"].isin(first["text"])], 30)  # jersey_names.py
    d = plays(None)[0]
    d = d[~d["text"].isin(pd.concat([first["text"], second["text"]]))].sample(frac=1, random_state=1)
    d = halves(d, EACH).sample(frac=1, random_state=2).reset_index(drop=True)
    d.insert(0, "play", range(1, len(d) + 1))
    d["text"] = d["text"].str.replace("{A}", "Player A", regex=False).str.replace("{B}", "Player B", regex=False).str.replace("\ufffd", "'", regex=False)
    FOLDER.mkdir(parents=True, exist_ok=True)
    d[["play", "text"]].assign(foul_on_A_yes_no="", doubt_0_1_2="", text_gives_it_away="", note="").to_csv(FOLDER / "to_read.csv", index=False, sep=";", encoding="utf-8-sig")
    d.assign(verdict=d["truth"].map({1: "foul", 0: "no foul"}))[["play", "verdict"]].to_csv(FOLDER / "key.csv", index=False, sep=";", encoding="utf-8-sig")
    print(f"{len(d)} plays in {FOLDER}")


if __name__ == "__main__":
    main()
