"""Three facts about the 30 trainings that the report has to declare. No filter is loaded, and no sentence of the author is read.

1. Validation error before and after: do small sets end worse than the original filter because they were memorised?
2. Near copies: test messages that equal a training message without punctuation, spaces and capital letters ("gg", "lol!").
3. The spread of the scores: every size has another scale.
Usage: uv run python pilot/chat/training_check.py     writes results/study/training_check.json
"""
import json
import re

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from retrain import ROOT, data

FOLDER, SIZES = ROOT / "results/study/training", (125, 250, 500, 1000, 2000, 7981)


def main():
    fit, _, test = data("current")
    plain = lambda t: re.sub(r"[\W_]+", "", str(t).lower())
    fit_plain = dict(zip(fit["id"].astype(str), fit["text"].map(plain)))
    test_plain, y = test["text"].map(plain).to_numpy(), test["y"].to_numpy()
    seen = lambda texts: np.isin(test_plain, list({t for t in texts if t}))
    out, copies = [], seen(fit_plain.values())
    for n in SIZES:
        rows = []
        for f in sorted(FOLDER.glob(f"{n}_[0-9].json")):
            looks = json.loads(f.read_text(encoding="utf-8"))["looks"]
            t = pd.read_csv(f.with_suffix(".csv")).query("part == 'test'")
            ids = {i for line in pd.read_csv(FOLDER / f"{f.stem}_steps.csv", dtype=str)["message_ids"] for i in line.split()}
            auc = lambda s, keep: roc_auc_score(y[keep], t[s].to_numpy()[keep])
            everyone = np.ones(len(y), bool)
            rows.append({"validation_error_before": looks[0]["validation_loss"], "validation_error_after": looks[-1]["validation_loss"], "near_copies_in_the_test": int(seen(fit_plain[i] for i in ids).sum()),
                         "league_gain": auc("step_128", everyone) - auc("step_0", everyone), "league_gain_without_near_copies": auc("step_128", ~copies) - auc("step_0", ~copies),
                         "spread_before": t["step_0"].std(), "spread_after": t["step_128"].std()})
        r = pd.DataFrame(rows)
        out.append({"messages": n, "trainings": len(r), "validation_error_after_lowest_and_highest": [round(float(v), 3) for v in (r["validation_error_after"].min(), r["validation_error_after"].max())], **{k: round(float(v), 3) for k, v in r.mean().items()}})
    res = {"test_messages": len(test), "test_messages_with_a_near_copy_in_the_7981": int(copies.sum()), "sizes": out}
    (ROOT / "results/study/training_check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
