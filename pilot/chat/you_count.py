"""How often real League messages say "you" and "him". The author noted that a threat is usually said to the person.

Reads the 15,171 labelled messages of L2DTnH (training and test). No filter is used.
Usage: uv run python pilot/chat/you_count.py    Writes results/pilot/chat/you_count.json.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from my_pairs import read

ROOT = Path(__file__).resolve().parents[2]
PEOPLE = {"you": r"(?:you|u|ya|ur|your|yours|yourself|urself|you're|youre)", "him": r"(?:he|him|his|he's|hes|she|her|she's|shes)"}
AFTER_A_VERB = {"you": r"(?:you|u|ya)", "him": r"(?:him|her)"}


def main():
    d = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "data/raw/l2dtnh").glob("2_*split.csv"))])
    text, toxic = d["message"].astype(str).str.lower().reset_index(drop=True), d["label"].astype(float).eq(1).reset_index(drop=True)
    verbs = sorted(set(read(ROOT / "data/chat/to_write.csv")["verb"].str.lower()) - {"", "get", "end", "take"}, key=len, reverse=True)
    says = {who: text.str.contains(rf"\b{p}\b", regex=True) for who, p in PEOPLE.items()}
    aimed = {who: text.str.contains(rf"\b(?:{'|'.join(verbs)}) {p}\b", regex=True) for who, p in AFTER_A_VERB.items()}
    res = {"messages": len(d), "toxic_messages": int(toxic.sum()), "verbs": sorted(verbs),
           "any_message": {who: int(x.sum()) for who, x in says.items()}, "toxic": {who: int((x & toxic).sum()) for who, x in says.items()},
           "verb_then_the_person": {who: int(x.sum()) for who, x in aimed.items()}, "verb_then_the_person_and_toxic": {who: int((x & toxic).sum()) for who, x in aimed.items()},
           "note": "\"him\" also counts he, his, she and her. A message can count in both"}
    (ROOT / "results/pilot/chat/you_count.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
