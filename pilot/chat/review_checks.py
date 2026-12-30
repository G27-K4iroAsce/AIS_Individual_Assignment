"""ADDED AFTER THE RESULTS, asked by the reviewers of the draft (docs/experiment-plan.md, "Checks that the reviewers of the draft asked for").

1. The change of the threat AUC, and of the share of threats flagged at the 5% line, with whole verbs drawn again and not whole pairs.
   The 31 pairs have 13 verbs. The intervals with whole pairs are calculated too, to see that they are the ones of kept.json.
2. How many of the 12 plain insults are flagged, before and after the training, next to the threats.
3. The widest interval: whole verbs and also the five trainings drawn again. And the change from 125 to 7,981 messages.
4. The positive control from the original filter: every filter is measured inside the same five folds. Also apart for the threats that
   share a word (such as "address") with the learned threats, and for the 13 that do not (asked by the second review, 30 December, 18:40).
5. Do the words add up? How much the words of the threat side raise the score next to the violent verb, and next to "meet".
6. The original filter with a line as strict as each trained filter has at 0.5: the same share of harmless League TEST messages passes.
7. How often a threat scores above a harmless, and above a toxic, League message of the test.
It only reads saved scores. The 5% line of each filter is taken as known in 1 and 2, as in kept.json. An agent had already calculated 3
to 7 with its own code, so nothing here was predicted before.

Usage: uv run python pilot/chat/review_checks.py study     (half a minute)
Writes results/study/review_checks.json.
"""
import json

import numpy as np
import pandas as pd

import amount as a
from pairs_training import FOLDS, folds
from retrain import data

SIZES, SEEDS, AFTER = (125, 250, 500, 1000, 2000, 7981), range(5), f"step_{a.STEPS}"
STUDY = a.ROOT / "results/study"


def say(draws):
    """The first draw is the real sample."""
    return {"value": round(float(draws[0]), 3), "interval_95": [round(float(np.quantile(draws[1:], q)), 3) for q in (0.025, 0.975)]}


def inside_the_folds(d):
    """4 and 5. Each threat is compared only with the game sentences of its own fold, as in pairs_training.py. One filter is one list of
    124 scores: in the positive control, each sentence has the score of the filter that did not learn its verb from pairs."""
    kept = {s: pd.read_csv(STUDY / f"kept/7981_{s}.csv") for s in SEEDS}

    def learned(which, part):
        """One list of 124 scores per training."""
        every = [pd.concat([pd.read_csv(STUDY / f"pairs_training/{which}_{k}_{s}.csv") for k in range(FOLDS)]) for s in SEEDS]
        return [t[t["part"] == part].set_index("row")["after"].sort_index().to_numpy() for t in every]

    names = {"pairs": "study", "meet": "harmless_verb"}
    z = {(f, v): [t.loc[t["part"] == part, step].to_numpy() for t in kept.values()] for f, step in (("original", "step_0"), ("all_the_league_chat", AFTER)) for v, part in names.items()}
    z |= {(f"{w}_pairs", v): learned(w, v) for w in ("without", "with") for v in names}
    place, rng = folds(d), np.random.default_rng(0)
    groups = [sorted(g for g in place if place[g] == k) for k in range(FOLDS)]
    n, order = len(place), {g: i for i, g in enumerate(sorted(place))}
    row = {(who, m): d[(d["target"] == who) & (d["meaning"] == m)].sort_values("group").index for who in ("you", "him") for m in ("game", "real")}
    inside = [np.vstack([np.full(len(g), 1 / len(g)), rng.multinomial(len(g), np.full(len(g), 1 / len(g)), size=10000) / len(g)]) for g in groups]
    whole = np.vstack([np.full(n, 1 / n), a.drawn_again(n)])

    def auc(name):
        wins = np.mean([(np.sign(np.subtract.outer(q[row[w, "real"]], q[row[w, "game"]])) + 1) / 2 for q in z[name] for w in ("you", "him")], axis=0)
        cut = [np.array([order[x] for x in g]) for g in groups]
        return sum(len(g) / n * np.einsum("di,ij,dj->d", t, wins[np.ix_(c, c)], t) for g, t, c in zip(groups, inside, cut)), whole @ np.diag(wins)

    def threats_of(name, chosen):
        """The same AUC, but only with the threats of the chosen pairs. The game sentences are all the ones of the fold."""
        wins = np.mean([(np.sign(np.subtract.outer(q[row[w, "real"]], q[row[w, "game"]])) + 1) / 2 for q in z[name] for w in ("you", "him")], axis=0)
        up = down = 0
        for g, t in zip(groups, inside):
            c, keep = np.array([order[x] for x in g]), np.array([x in chosen for x in g])
            up = up + len(g) * np.einsum("di,ij,dj->d", t * keep, wins[np.ix_(c, c)], t)
            down = down + len(g) * (t * keep).sum(1)
        return up / down

    got = {k: auc(k) for k in z}
    control = {f: {"auc": round(float(got[f, "pairs"][0][0]), 3), "wins_in_its_own_pair": round(float(got[f, "pairs"][1][0]), 3), "auc_with_meet": round(float(got[f, "meet"][0][0]), 3)} for f in ("original", "all_the_league_chat", "without_pairs", "with_pairs")}
    control["with_pairs_minus_original"] = {"auc": say(got["with_pairs", "pairs"][0] - got["original", "pairs"][0]), "wins_in_its_own_pair": say(got["with_pairs", "pairs"][1] - got["original", "pairs"][1]), "auc_with_meet": say(got["with_pairs", "meet"][0] - got["original", "meet"][0])}

    new = set(json.loads((STUDY / "pairs_training.json").read_text(encoding="utf-8"))["pairs_whose_threat_words_were_not_learned"])
    rises = {}
    for name, chosen in (("threats_without_a_learned_word", new), ("threats_with_a_learned_word", set(place) - new)):
        old, trained = threats_of(("original", "pairs"), chosen), threats_of(("with_pairs", "pairs"), chosen)
        rises[name] = trained - old
        control[name] = {"threats": len(chosen), "original": round(float(old[0]), 3), "with_pairs": round(float(trained[0]), 3), "rise": say(rises[name])}
    control["rise_with_a_learned_word_minus_without"] = say(rises["threats_with_a_learned_word"] - rises["threats_without_a_learned_word"])

    def lift(name):
        """Threat minus its own game sentence, in log-odds, one number per pair."""
        q = np.mean(z[name], axis=0)
        return np.mean([q[row[w, "real"]] - q[row[w, "game"]] for w in ("you", "him")], axis=0)

    words = {}
    for f in ("original", "all_the_league_chat", "with_pairs"):
        verb, meet = lift((f, "pairs")), lift((f, "meet"))
        words[f] = {"next_to_the_violent_verb": say(whole @ verb), "next_to_meet": say(whole @ meet), "difference": say(whole @ (verb - meet))}
    real = (d["meaning"] == "real").to_numpy()
    code = d.loc[real, "group"].map(order).to_numpy()
    for v in names:
        share = np.mean([q[real] > 0 for q in z["with_pairs", v]], axis=0)
        words["with_pairs"][f"threat_sentences_flagged_at_0.5_{v}"] = say(whole @ (np.bincount(code, share, minlength=n) / 2))
    return control, words


def against_league(d):
    """6 and 7."""
    test = data("current")[2].reset_index(drop=True)
    y, match, real = test["y"].to_numpy(), pd.factorize(test["chatlog_id"])[0], (d["meaning"] == "real").to_numpy()
    n, matches, code = d["group"].nunique(), match.max() + 1, pd.factorize(d.loc[real, "group"])[0]
    w_pair, w_match = np.vstack([np.full(n, 1 / n), a.drawn_again(n)]), np.vstack([np.full(matches, 1 / matches), np.random.default_rng(1).multinomial(matches, np.full(matches, 1 / matches), size=10000) / matches])

    def above(threat, chat, kind):
        """Threats x matches: how many League messages of this kind score below. Then the share, for each draw of pairs and matches."""
        k = y == kind
        below = np.array([np.bincount(match[k], (np.sign(t - chat[k]) + 1) / 2, minlength=matches) for t in threat])
        by_group = np.array([below[code == g].mean(0) for g in range(n)])
        return np.einsum("di,ij,dj->d", w_pair, by_group, w_match) / (w_match @ np.bincount(match[k], minlength=matches))

    strict, rank, base = [], [], None
    for size in SIZES:
        rows, wins = [], {0: [], 1: []}
        for s in SEEDS:
            t = pd.read_csv(STUDY / f"kept/{size}_{s}.csv")
            (ours0, chat0), (ours, chat) = ((t.loc[t["part"] == "study", c].to_numpy(), t.loc[t["part"] == "test", c].to_numpy()) for c in ("step_0", AFTER))
            passed = float((chat[y == 0] > 0).mean())
            line = float(np.quantile(chat0[y == 0], 1 - passed))
            rows.append([passed, (ours[real] > 0).mean(), (ours0[real] > line).mean(), (chat[y == 1] > 0).mean(), (chat0[y == 1] > line).mean()])
            for kind in wins:
                wins[kind].append(above(ours[real], chat, kind))
        base = base or {kind: above(ours0[real], chat0, kind) for kind in wins}
        strict.append({"messages": size} | dict(zip(("harmless_flagged", "threats_trained", "threats_original", "toxic_trained", "toxic_original"), (round(float(x), 3) for x in np.mean(rows, axis=0)))))
        rank.append({"messages": size} | {name: {"before": say(base[kind]), "after": say(np.mean(wins[kind], axis=0)), "change": say(np.mean(wins[kind], axis=0) - base[kind])} for kind, name in ((0, "above_harmless"), (1, "above_toxic"))})
    return strict, rank


def main():
    if a.SET != "study":
        raise SystemExit("write study at the end")
    d, harmless = a.pairs().reset_index(drop=True), (data("current")[1]["y"] == 0).to_numpy()
    verb = d.drop_duplicates("group").set_index("group")["word"].sort_index()
    code, names = pd.factorize(verb)
    pairs, verbs = len(verb), len(names)
    by_pair = a.drawn_again(pairs)
    by_verb = a.drawn_again(verbs)[:, code]  # a pair counts as often as its verb was drawn
    by_verb = by_verb / by_verb.sum(1, keepdims=True)
    at = {(who, m): d[(d["target"] == who) & (d["meaning"] == m)].sort_values("group").index for who in ("him", "you") for m in ("game", "real")}
    threats = (d["meaning"] == "real").to_numpy()

    def wins(z):
        """Pairs x pairs: the threat of the row above the game sentence of the column, "you" and "him" apart."""
        return np.mean([np.sign(np.subtract.outer(z[at[w, "real"]], z[at[w, "game"]])) / 2 + 0.5 for w in ("him", "you")], axis=0)

    def flagged(z, line):
        """Share of the two threats of each pair that is flagged."""
        return pd.Series(z[threats] > line).groupby(d.loc[threats, "group"].to_numpy()).mean().sort_index().to_numpy()

    res = {"pairs": pairs, "verbs": verbs, "pairs_of_each_verb": {names[k]: int((code == k).sum()) for k in range(verbs)}, "insults": 12, "threats": int(threats.sum()), "sizes": []}
    every_gain = {}
    for n in SIZES:
        gain, change, insults = [], [], {"usual_line": [], "5_percent": []}
        lowest = []
        for s in SEEDS:
            t = pd.read_csv(STUDY / f"kept/{n}_{s}.csv")
            z = {k: {step: t.loc[t["part"] == k, step].to_numpy() for step in ("step_0", AFTER)} for k in ("study", "insults", "validation")}
            line = {step: float(np.quantile(z["validation"][step][harmless], 1 - a.FALSE_ALARMS)) for step in ("step_0", AFTER)}
            gain.append(wins(z["study"][AFTER]) - wins(z["study"]["step_0"]))
            change.append(flagged(z["study"][AFTER], line[AFTER]) - flagged(z["study"]["step_0"], line["step_0"]))
            insults["usual_line"].append([int((z["insults"][step] > 0).sum()) for step in line])
            insults["5_percent"].append([int((z["insults"][step] > line[step]).sum()) for step in line])
            lowest.append([round(float(1 / (1 + np.exp(-z["insults"][step].min()))), 2) for step in line])
        gains, gain, change = gain, np.mean(gain, axis=0), np.mean(change, axis=0)
        row = {"messages": n, "threat_auc_change": round(float(gain.mean()), 3), "threats_flagged_at_5_percent_change": round(float(change.mean()), 3)}
        for name, w in (("whole_pairs", by_pair), ("whole_verbs", by_verb)):
            row[name] = {"threat_auc": a.interval(np.einsum("di,ij,dj->d", w, gain, w), len(SIZES)), "threats_flagged_at_5_percent": a.interval(w @ change, len(SIZES))}
        row["insults_flagged_before_and_after"] = {k: {"before": v[0][0], "after_each_training": [x[1] for x in v]} for k, v in insults.items()}
        row["lowest_insult_score_before_and_after"] = {"before": lowest[0][0], "after_each_training": [x[1] for x in lowest]}
        both = np.einsum("ds,sij,di,dj->d", a.drawn_again(len(SEEDS)), np.array(gains), by_verb, by_verb, optimize=True)
        row["whole_verbs_and_trainings"] = {"threat_auc": a.interval(both, len(SIZES))}
        every_gain[n] = gain
        res["sizes"].append(row)
        print(json.dumps(row), flush=True)
    more = every_gain[7981] - every_gain[125]
    res["from_125_to_7981"] = {"threat_auc_change": round(float(more.mean()), 3), **a.interval(np.einsum("di,ij,dj->d", by_pair, more, by_pair), 1)}
    res["positive_control"], res["words_add_up"] = inside_the_folds(d)
    res["same_strictness_as_the_trained_filter_at_0.5"], res["threats_above_league_messages"] = against_league(d)
    print(json.dumps({k: v for k, v in res.items() if k != "sizes"}, indent=1))
    (STUDY / "review_checks.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
