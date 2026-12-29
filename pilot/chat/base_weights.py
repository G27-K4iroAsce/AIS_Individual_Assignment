"""Save the weights of the words in the original filter, one row per sentence. "amount.py report" uses them but keeps only the averages.

An agent asked for this file, so that anyone can recalculate "verb: threat minus game" without a filter. No number changes.
Usage: uv run python pilot/chat/base_weights.py study kept     writes results/study/kept/base_push.csv
"""
import json

import torch

import amount as a

if __name__ == "__main__":
    torch.set_num_threads(2)
    w = a.explain("base")
    w.round(4).to_csv(a.FOLDER / "base_push.csv", index=False)
    saved = json.loads((a.ROOT / "results/study/kept.json").read_text(encoding="utf-8"))["before_training"]
    print({k: round(float(v), 3) for k, v in a.averages(w).items()}, "| in kept.json:", {k: v for k, v in saved.items() if "push" in k})
