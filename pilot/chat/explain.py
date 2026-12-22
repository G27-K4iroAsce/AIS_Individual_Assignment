"""Pilot: score League messages with one toxicity filter and explain its decisions.

Usage: uv run python pilot/chat/explain.py base|lol

Writes to results/pilot/chat/:
  predictions_<filter>.csv   toxicity score of every test message
  words_<filter>.csv         Shapley value of every word in the explained messages
  swaps_<filter>.csv         score after replacing a champion's name with another
"""
import itertools
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import AutoModelForSequenceClassification, BertTokenizerFast

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/l2dtnh"
OUT = ROOT / "results/pilot/chat"
FOLDER = {"base": "toxic-bert", "lol": "toxic-bert-lol"}
EXACT_UP_TO = 8       # words; longer messages use sampled orderings
ORDERINGS = 40
SWAP_CHAMPIONS = ["Teemo", "Yasuo", "Lux", "Garen", "Jinx", "Thresh", "Ahri", "Udyr"]


class Filter:
    def __init__(self, name):
        folder = ROOT / "models" / FOLDER.get(name, name)
        self.tok = BertTokenizerFast.from_pretrained(folder)
        self.model = AutoModelForSequenceClassification.from_pretrained(folder, dtype=torch.float32).eval()
        self.multi = self.model.config.num_labels > 2

    @torch.no_grad()
    def logit(self, texts, batch=128, label=0):
        """Log-odds that each text is toxic, or has another of Toxic-BERT's six labels."""
        order = np.argsort([len(t) for t in texts])
        out = np.empty(len(texts))
        for i in range(0, len(texts), batch):
            idx = order[i:i + batch]
            enc = self.tok([texts[j] for j in idx], padding=True, truncation=True, max_length=128, return_tensors="pt")
            z = self.model(**enc).logits
            # Toxic-BERT has six independent labels, "toxic" first. The League version has two.
            out[idx] = (z[:, label] if self.multi else z[:, 1] - z[:, 0]).double().numpy()
        return out


def shapley(flt, words, rng):
    """Contribution of each word, with hidden words replaced by [MASK]."""
    n = len(words)
    text = lambda keep: " ".join(w if k else "[MASK]" for w, k in zip(words, keep))
    if n <= EXACT_UP_TO:
        sets = list(itertools.product([0, 1], repeat=n))
        value = dict(zip(sets, flt.logit([text(s) for s in sets])))
        phi = np.zeros(n)
        for s in sets:
            size = sum(s)
            for i in range(n):
                if not s[i]:
                    weight = math.factorial(size) * math.factorial(n - size - 1) / math.factorial(n)
                    phi[i] += weight * (value[s[:i] + (1,) + s[i + 1:]] - value[s])
        return phi, value[(1,) * n] - value[(0,) * n]
    orders = [rng.permutation(n) for _ in range(ORDERINGS // 2)]
    orders += [o[::-1] for o in orders]
    paths = []
    for o in orders:
        keep = [0] * n
        paths.append(text(keep))
        for i in o:
            keep[i] = 1
            paths.append(text(keep))
    v = flt.logit(paths).reshape(len(orders), n + 1)
    phi = np.zeros(n)
    for o, row in zip(orders, v):
        phi[o] += np.diff(row)
    return phi / len(orders), v[0, -1] - v[0, 0]


def main(name):
    torch.set_num_threads(4)
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    test = pd.read_csv(RAW / "2_16000_chatlogs_english_only_test_split.csv", sep=None, engine="python", encoding="utf-8-sig", keep_default_na=False)
    flt = Filter(name)
    test["logit"] = flt.logit(test["message"].astype(str).tolist())
    test["score"] = 1 / (1 + np.exp(-test["logit"]))
    test[["id", "message", "label", "champion_name", "score", "logit"]].to_csv(OUT / f"predictions_{name}.csv", index=False)

    # Explain every toxic message, and a fixed random sample of harmless ones.
    toxic = test.index[test["label"].astype(int) == 1]
    harmless = rng.choice(test.index[test["label"].astype(int) == 0], 200, replace=False)
    rows, gap = [], 0.0
    for i in list(toxic) + sorted(harmless):
        words = str(test.at[i, "message"]).split()[:40]
        if not words:
            continue
        phi, total = shapley(flt, words, rng)
        gap = max(gap, abs(phi.sum() - total))
        rows += [(i, k, w, p) for k, (w, p) in enumerate(zip(words, phi))]
    pd.DataFrame(rows, columns=["row", "position", "word", "shapley"]).to_csv(OUT / f"words_{name}.csv", index=False)
    print(name, "largest gap between word values and score change:", round(gap, 6))

    champions = {c.lower() for c in test["champion_name"].astype(str) if c.isalpha()}
    rows = []
    for i, m in test["message"].astype(str).items():
        found = [w for w in re.findall(r"[A-Za-z]+", m) if w.lower() in champions]
        if found:
            pattern = re.compile(rf"\b{found[0]}\b")
            rows += [(i, found[0], c, pattern.sub(c.lower(), m)) for c in SWAP_CHAMPIONS]
    swaps = pd.DataFrame(rows, columns=["row", "original", "champion", "message"])
    swaps["logit"] = flt.logit(swaps["message"].tolist())
    swaps.to_csv(OUT / f"swaps_{name}.csv", index=False)
    print(name, "messages naming a champion:", swaps["row"].nunique())


if __name__ == "__main__":
    main(sys.argv[1])
