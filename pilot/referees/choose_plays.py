"""Makes the lists of plays to read by hand for ideas 5 and 6.

The descriptions pass the same word filter as the pilot. The 160 plays used in the pilot,
plays almost equal to those, and plays that mention another person are left out. Writes three files in data/plays/ (";" between columns, so that a Portuguese
Excel opens them):
  to_read.csv   for idea 6: descriptions in random order, as many fouls as clean plays, with
                the two players' names and the verdict hidden, and empty columns to fill in
  key.csv       the league's verdict for each number. Do not open it before you finish.
  missed.csv    for idea 5: 50 violations that referees missed, chosen at random
It never overwrites lists that already exist.

Usage: uv run python pilot/referees/choose_plays.py
"""
from difflib import SequenceMatcher

import pandas as pd

from jersey_names import pilot_plays
from jersey_swap import ROOT, other_people, plays
from label_sources import load

FOLDER = ROOT / "data/plays"
EACH = 200  # at most, for each verdict


def halves(d, n):
    return pd.concat([d[d["truth"] == v].head(n) for v in (0, 1)])


def main():
    if (FOLDER / "to_read.csv").exists():
        raise SystemExit("data/plays/to_read.csv already exists. Move it first if you want a new list.")
    used = pd.concat([plays(100)[0]["text"], pilot_plays(60)["text"]]).tolist()  # jersey_swap.py and jersey_names.py

    def seen(text):
        m = SequenceMatcher(b=text)  # keeps the longer preparation for the text that stays
        return any(m.set_seq1(u) or (m.quick_ratio() > 0.9 and m.ratio() > 0.9) for u in used)

    d = plays(None)[0]
    d = d[[not other_people(t) and not seen(t) for t in d["text"]]].sample(frac=1, random_state=1)
    d = halves(d, min(EACH, d["truth"].value_counts().min())).sample(frac=1, random_state=2).reset_index(drop=True)
    d.insert(0, "play", range(1, len(d) + 1))
    d["text"] = d["text"].str.replace("{A}", "Player A", regex=False).str.replace("{B}", "Player B", regex=False).str.replace("\ufffd", "'", regex=False)
    FOLDER.mkdir(parents=True, exist_ok=True)
    d[["play", "text"]].assign(foul_on_A_yes_no="", doubt_0_1_2="", text_gives_it_away="", note="").to_csv(FOLDER / "to_read.csv", index=False, sep=";", encoding="utf-8-sig")
    d.assign(verdict=d["truth"].map({1: "foul", 0: "no foul"}))[["play", "verdict"]].to_csv(FOLDER / "key.csv", index=False, sep=";", encoding="utf-8-sig")
    print(f"{len(d)} plays in {FOLDER}")
    m = load()
    m = m[(m["truth"] == 1) & (m["referee"] == 0) & m["comments"].notna()].sample(50, random_state=0).reset_index(drop=True)
    m = m.assign(play=range(1, 51), why_would_a_referee_miss_it="")[["play", "call_type", "committing", "disadvantaged", "comments", "why_would_a_referee_miss_it"]]
    m.to_csv(FOLDER / "missed.csv", index=False, sep=";", encoding="utf-8-sig")


if __name__ == "__main__":
    main()
