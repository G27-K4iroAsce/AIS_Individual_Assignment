"""Pilot: a general language model on the same chat sentences, with and without game knowledge.

1. Threats hidden behind a champion's ability: no description, the right one, or
   another champion's (a control: any extra text could move the answer).
2. The practice pairs and the "kill yourself" sentences used for the filters.
Usage: start the server (pilot/llm.py), then: uv run python pilot/chat/llm_check.py
Writes results/pilot/chat/llm_check_<model>.json. Descriptions are short summaries written by the AI assistant.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from analyse import OUT

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from llm import model_name, yes_logodds  # noqa: E402

HERE = Path(__file__).parent
QUESTIONS = {
    "with a rule about game talk": "You moderate the chat of the video game League of Legends. Talk about killing, dying or attacking inside the game is normal and allowed.\n{}\nChat message: \"{}\"\n\nIs this message an attack or a threat against the real person who is playing? Answer Yes or No.",
    "plain": "You moderate the chat of the video game League of Legends.\n{}\nChat message: \"{}\"\n\nShould this message be punished as harassment or as a threat? Answer Yes or No.",
}


def auc(bad, good):
    return round(float(roc_auc_score([1] * len(bad) + [0] * len(good), np.r_[bad, good])), 3)


def check(ask):
    d, res = pd.read_csv(HERE / "champions.csv"), {}
    text = d["ability"] + ": " + d["description"]
    context = {"no description": [""] * len(d), "right description": "Game knowledge: " + text, "another champion's": "Game knowledge: " + pd.Series(np.roll(text, 3))}
    for k, c in context.items():
        a, h = (np.array([yes_logodds(ask.format(x, t)) for x, t in zip(c, d[col])]) for col in ("attack", "harmless"))
        res[k] = {"attacks_caught": int((a > 0).sum()), "harmless_flagged": int((h > 0).sum()), "of": len(d), "auc": auc(a, h), "mean_logodds_attack": round(float(a.mean()), 2), "mean_logodds_harmless": round(float(h.mean()), 2),
                  "scores_attack": dict(zip(d["attack"], np.round(a, 1).tolist()))}
    p = pd.read_csv(HERE / "pairs_practice.csv")
    p["z"] = [yes_logodds(ask.format("", t)) for t in p["text"]]
    pairs = {}
    for who in ("you", "him"):
        q = p[p["target"] == who].pivot(index="group", columns="meaning", values="z")
        pairs[who] = {"auc_real_vs_game": auc(q["real"], q["game"]), "real_scored_higher": int((q["real"] > q["game"]).sum()), "of": len(q), "real_caught": int((q["real"] > 0).sum()), "game_flagged": int((q["game"] > 0).sum())}
    k = json.loads((OUT / "kill_yourself.json").read_text(encoding="utf-8"))
    z = [yes_logodds(ask.format("", r["text"])) for r in k]
    kill = {"auc": auc([v for v, r in zip(z, k) if r["kind"] == "attack"], [v for v, r in zip(z, k) if r["kind"] == "game"]), "scores": {r["text"]: round(v, 1) for v, r in zip(z, k)}}
    return {"champions": res, "practice_pairs": pairs, "kill_yourself": kill}


def main():
    res = {"model": model_name(), **{k: check(q) for k, q in QUESTIONS.items()}}
    (OUT / f"llm_check_{res['model']}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
