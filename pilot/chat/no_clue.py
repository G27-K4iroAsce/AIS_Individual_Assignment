"""How did players label "kill you" when the message does not say if it is about the game?

For discussion question 6 in docs/ideas/all-ideas.md. It only counts labels, no filter is used.

    uv run python pilot/chat/no_clue.py

Reads the English messages of L2DTnH and writes results/pilot/chat/no_clue.json, with message ids and no text.
"""
import json

import pandas as pd

from retrain import RAW, ROOT, read

OUT = ROOT / "results/pilot/chat/no_clue.json"
PATTERNS = {
    "kill_you": r"\bkill\w*\s+(?:u|you)\b",
    "go_die": r"\bgo die\b",
}
CLUE = r"\birl\b|real life|\bin game\b|\bingame\b"


def main():
    parts = [read(RAW / f"2_16000_chatlogs_english_only_{s}_split.csv", sep=None, engine="python", encoding="utf-8-sig") for s in ("train", "test")]
    d = pd.concat(parts, ignore_index=True)
    text, toxic = d["message"].astype(str).str.lower(), d["label"].astype(float).astype(int)
    out = {"messages": len(d)}
    for name, pattern in PATTERNS.items():
        hit = text.str.contains(pattern, regex=True)
        out[name] = {
            "pattern": pattern,
            "messages": int(hit.sum()),
            "toxic": int(toxic[hit].sum()),
            "with_a_clue": int((hit & text.str.contains(CLUE, regex=True)).sum()),
            "ids_harmless": [str(i) for i in d.loc[hit & (toxic == 0), "id"]],
            "ids_toxic": [str(i) for i in d.loc[hit & (toxic == 1), "id"]],
        }
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
