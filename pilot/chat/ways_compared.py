"""ADDED AFTER THE RESULTS: is a longer training enough to explain why the authors' way gives a better League filter?

The question is in docs/experiment-plan.md ("The two other ways, one against the other"). recipe.py changes four things at once
against the main study, and longer.py only the length and the choice of the best moment. Here the filters of recipe.py are compared
with the ones of longer.py, with the same messages and seeds. Whole matches and whole pairs are drawn again for the intervals.
It also counts how often the filter with the lowest validation loss is the one with the highest validation AUC, and gives the change
of the threat AUC of each way with an interval corrected for the six cases (two ways, three amounts) and not only for three amounts.
It only reads saved scores.

Usage: uv run python pilot/chat/ways_compared.py study
Writes results/study/ways_compared.json.
"""
import json

import pandas as pd

import amount as a
import recipe as r
from retrain import data

LONGER = a.ROOT / "results/study/longer"


def main():
    if a.SET != "study":
        raise SystemExit("write study at the end")
    r.same_sentences()
    test, k, out = data("current")[2], len(r.SIZES), []
    read = lambda folder, n, end: [pd.read_csv(folder / f"{n}_{s}{end}.csv") for s in r.SEEDS]
    for n in r.SIZES:
        authors, longer = (read(folder, n, "") for folder in (r.FOLDER, LONGER))
        pairs = [x.drop(columns="step_0").merge(y[["part", "row", r.LAST]].rename(columns={r.LAST: "step_0"}), on=["part", "row"], validate="1:1") for x, y in zip(read(r.FOLDER, n, "_pairs"), read(LONGER, n, "_pairs"))]
        runs = [json.loads((LONGER / f"{n}_{s}.json").read_text(encoding="utf-8")) for s in r.SEEDS]
        kept = [next(x["validation_auc"] for x in run["looks"] if x["step"] == run["steps_of_the_kept_filter"]) for run in runs]
        out.append({"messages": n, "league_authors_way_minus_longer": r.better_league(authors, longer, test, k), "threats_authors_way_minus_longer": a.threat_change(pairs, a.SET, k),
                    "threat_change_corrected_for_six_cases": {way: a.threat_change(read(folder, n, "_pairs"), a.SET, 2 * k)["interval_for_all_sizes"] for way, folder in (("authors_way", r.FOLDER), ("longer", LONGER))},
                    "longer_validation_auc_of_the_kept_filter": kept, "longer_highest_validation_auc": [max(x["validation_auc"] for x in run["looks"]) for run in runs]})
    for x in out:
        x["threats_authors_way_minus_longer"].pop("own_twin_scores_lower_before_and_after")  # its names are about before and after a training
    worse = sum(b > c for x in out for c, b in zip(x["longer_validation_auc_of_the_kept_filter"], x["longer_highest_validation_auc"]))
    res = {"trainings_where_another_moment_had_a_higher_validation_auc": worse, "of": len(out) * len(r.SEEDS), "sizes": out}
    part = a.ROOT / "results/study/ways_compared.tmp"
    part.write_text(json.dumps(res, indent=1), encoding="utf-8")
    part.replace(part.with_suffix(".json"))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
