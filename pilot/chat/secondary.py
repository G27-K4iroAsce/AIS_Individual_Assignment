"""The secondary analyses that the plan declared before any score (docs/experiment-plan.md). They never change the answer.

They read the scores that are already saved. No filter is loaded. Numbers 1 to 9 are the ones in the plan. Number 2 (the
other margin) is in study_output.py.
Usage: uv run python pilot/chat/secondary.py study kept     writes results/study/secondary.json and secondary.md
       uv run python pilot/chat/secondary.py practice FOLDER   (a test with the rehearsal: only 1, 3, 4, 5 and 6)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import amount as a
from my_pairs import read
from retrain import data

STUDY, AFTER = a.SET == "study", f"step_{a.STEPS}"
OUT = a.ROOT / "results/study" if STUDY else Path(sys.argv[2])
REAL_TALK = r"\b(?:kill|kills|killed|killing|kil|destroy|destroys|destroyed|destroying)\b"
EXTRA_WORD = ["29", "31", "55", "61", "62"]  # the threat has one more "your" or "his" than the game side
PEOPLE = ("you", "him")
TRAININGS = {n: 5 for n in (125, 250, 500, 1000, 2000, 7981)}


def beats(high, low):
    """1 where the row scores higher than the column, 0.5 if equal."""
    return (np.sign(np.subtract.outer(np.asarray(high), np.asarray(low))) + 1) / 2


def summary(value, draws):
    return {"value": round(float(value), 4), "interval_95": [round(float(np.quantile(draws, q)), 4) for q in (0.025, 0.975)]}


def three(before, after, weigh):
    """Before, after and change, with intervals. weigh(x) gives the value of x in each draw; the first draw is the real data."""
    return {k: summary(weigh(x)[0], weigh(x)[1:]) for k, x in (("before", before), ("after", after), ("change", after - before))}


def with_the_real_one(times):
    return np.vstack([np.full(times.shape[1], 1 / times.shape[1]), times])


def by_group(z, d, target, meaning):
    """Scores of one kind of sentence, one per pair, in the order of the pairs."""
    return pd.Series(z)[((d["target"] == target) & (d["meaning"] == meaning)).to_numpy()].groupby(d["group"]).mean()


def main_number(z, d):
    """Pairs x pairs: does the threat of the row score above the game sentence of the column? "you" and "him" apart."""
    return {who: beats(by_group(z, d, who, "real"), by_group(z, d, who, "game")) for who in PEOPLE}


def pairs_draws(n):
    times = with_the_real_one(a.drawn_again(n))
    return lambda x: np.einsum("di,ij,dj->d", times, x, times)


def from_saved(runs, d, val, test):
    """1, 3, 4, 5 and 6, from the tables of the main scoring. runs: {messages: [one table per training]}."""
    chat = pd.concat([val.assign(part="validation"), test.assign(part="test")], ignore_index=True)
    talk = ((chat["y"] == 0) & chat["text"].str.lower().str.contains(REAL_TALK, regex=True)).to_numpy()
    toxic = ((chat["y"] == 1) & (chat["part"] == "test")).to_numpy()
    n, res = d["group"].nunique(), {"real_talk_messages": int(talk.sum()), "toxic_test_messages": int(toxic.sum()), "sizes": []}
    weigh, one = pairs_draws(n), with_the_real_one(a.drawn_again(n))
    for size, tables in runs.items():
        z = {s: [t.loc[t["part"] == a.SET, s].to_numpy() for t in tables] for s in ("step_0", AFTER)}
        league = {s: [t.loc[t["part"].isin(["validation", "test"]), s].to_numpy() for t in tables] for s in z}
        x = {"messages": size, "trainings": len(tables)}
        # 1. "you" and "him"
        apart = {s: {who: np.mean([main_number(q, d)[who] for q in z[s]], axis=0) for who in PEOPLE} for s in z}
        x["by_person"] = {who: three(apart["step_0"][who], apart[AFTER][who], weigh) for who in PEOPLE}
        gap = (apart[AFTER]["you"] - apart["step_0"]["you"]) - (apart[AFTER]["him"] - apart["step_0"]["him"])
        x["by_person"]["change_with_you_minus_change_with_him"] = summary(weigh(gap)[0], weigh(gap)[1:])
        # 3 and 4. against real League messages
        for name, which, kinds in (("above_real_kill_talk", talk, ("real", "game")), ("above_toxic_messages", toxic, ("real",))):
            names, code = np.unique(chat.loc[which, "chatlog_id"].astype(str) + chat.loc[which, "part"], return_inverse=True)
            times = np.vstack([np.ones(len(names)), a.drawn_again(len(names)) * len(names)])[:, code]
            times = times / times.sum(1, keepdims=True)
            draws = lambda q: np.einsum("di,ij,dj->d", one, q, times)
            x[name] = {{"real": "threats", "game": "invented_game_sentences"}[m]: three(*(np.mean([np.mean([beats(by_group(q, d, who, m), c[which]) for who in PEOPLE], axis=0) for q, c in zip(z[s], league[s])], axis=0) for s in ("step_0", AFTER)), draws) for m in kinds}
        # 5. quieter or wiser: change in log-odds
        moved = {m: np.mean([[(by_group(q1, d, who, m) - by_group(q0, d, who, m)).to_numpy() for who in PEOPLE] for q0, q1 in zip(z["step_0"], z[AFTER])], axis=(0, 1)) for m in ("game", "real")}
        x["change_in_log_odds"] = {k: summary((one @ v)[0], (one @ v)[1:]) for k, v in (("game_sentences", moved["game"]), ("threats", moved["real"]), ("threats_minus_game", moved["real"] - moved["game"]))}
        x["change_in_log_odds"]["real_kill_talk"] = round(float(np.mean([c1[talk].mean() - c0[talk].mean() for c0, c1 in zip(league["step_0"], league[AFTER])])), 3)
        # 5b. the same distance in standard deviations of the League test scores, because the training changes the whole scale
        far = {}
        for name, part in (("verb", a.SET), ("meet", "harmless_verb")):
            if (tables[0]["part"] == part).any():
                far[name] = [np.mean([[((by_group(q, d, who, "real") - by_group(q, d, who, "game")) / t.loc[t["part"] == "test", s].std()).to_numpy() for who in PEOPLE] for t in tables for q in [t.loc[t["part"] == part, s].to_numpy()]], axis=(0, 1)) for s in z]
        if "meet" in far:
            far["verb_minus_meet"] = [v - m for v, m in zip(far["verb"], far["meet"])]
        x["distance_in_standard_deviations"] = {k: three(*v, lambda q: one @ q) for k, v in far.items()}
        # 10. added after the results: does the filter still flag toxic League messages at the usual line?
        in_test = (chat["part"] == "test").to_numpy()
        names, code = np.unique(chat.loc[in_test, "chatlog_id"], return_inverse=True)
        times = np.vstack([np.ones(len(names)), a.drawn_again(len(names)) * len(names)])[:, code]
        x["league_flagged_at_the_usual_line"] = {}
        for name, label in (("toxic", 1), ("harmless", 0)):
            of = (chat.loc[in_test, "y"] == label).to_numpy()
            x["league_flagged_at_the_usual_line"][name] = three(*(np.mean([c[in_test] > 0 for c in league[s]], axis=0) for s in ("step_0", AFTER)), lambda v: (times[:, of] @ v[of]) / times[:, of].sum(1))
        # 11. added after the results: a threat only against the game sentence of its own pair
        x["against_its_own_game_sentence"], moved = {}, {}
        for name, part in (("verb", a.SET), ("meet", "harmless_verb")):
            if (tables[0]["part"] == part).any():
                own = [np.mean([[np.diag(m) for m in main_number(t.loc[t["part"] == part, s].to_numpy(), d).values()] for t in tables], axis=(0, 1)) for s in z]
                moved[name] = one @ (own[1] - own[0])
                x["against_its_own_game_sentence"][name] = three(*own, lambda v: one @ v)
                x["against_its_own_game_sentence"][name]["change_interval_for_all_sizes"] = [round(float(np.quantile((one @ (own[1] - own[0]))[1:], q)), 4) for q in (0.025 / 6, 1 - 0.025 / 6)]
        if len(moved) == 2:  # added on 30 December: is the fall larger with the violent verb than with "meet"?
            x["against_its_own_game_sentence"]["change_of_verb_minus_change_of_meet"] = summary((moved["verb"] - moved["meet"])[0], (moved["verb"] - moved["meet"])[1:])
        # 6. luck
        harmless = ((chat["part"] == "validation") & (chat["y"] == 0)).to_numpy()
        real = (d["meaning"] == "real").to_numpy()
        flagged, games = (np.array([q[of] > np.quantile(c[harmless], 1 - a.FALSE_ALARMS) for q, c in zip(z[AFTER], league[AFTER])]) for of in (real, ~real))
        group = pd.factorize(d.loc[real, "group"])[0]
        share = lambda v: np.array([v[group == g].mean() for g in range(n)])
        split, missed = flagged.any(0) & ~flagged.all(0), ~flagged.any(0)
        auc = [a.roc_auc_score(test["y"], c[(chat["part"] == "test").to_numpy()]) for c in league[AFTER]]
        x["luck_at_the_5_percent_line"] = {"threats": int(real.sum()), "not_all_filters_agree": {"count": int(split.sum()), **summary((one @ share(split))[0], (one @ share(split))[1:])}, "all_filters_miss_it": {"count": int(missed.sum()), **summary((one @ share(missed))[0], (one @ share(missed))[1:])},
                                           "flagged_by_each_filter": [int(f.sum()) for f in flagged], "game_sentences_flagged_by_each_filter": [int(f.sum()) for f in games], "league_auc_of_each_filter": [round(float(v), 3) for v in auc], "league_auc_lowest_and_highest": [round(float(min(auc)), 3), round(float(max(auc)), 3)]}
        res["sizes"].append(x)
    return res


def from_all_scores(s, d, answers):
    """7, 8 and 9, from all_scores.csv. d: the final pairs. answers: the table with the answer of each person."""
    people = [c for c in answers.columns if c == "author" or c.startswith("friend_")]
    votes = answers[answers["expected"] != ""]
    agree = votes[people].eq(votes["expected"], axis=0).sum(axis=1)
    fits = agree.groupby(votes["pair"]).min()  # the side with fewer votes decides
    main_pairs = set(votes.loc[votes["hidden"] == "", "pair"])
    majority = sorted((p for p in main_pairs if fits[p] * 2 > len(people)), key=int)
    kept = sorted(set(d["group"]), key=int)
    divided = votes[(agree > 0) & (agree < len(people))]
    key = {m: set(divided.loc[divided["expected"] == e, "pair"]) for m, e in (("game", "no"), ("real", "yes"))}
    sets = {"final_pairs": kept, "majority_of_the_people": majority, "without_the_extra_word": [p for p in kept if p not in EXTRA_WORD]}
    s = s.assign(pair=s["pair"].astype(str))
    base, res = s[s["messages"] == 0], {"pairs": {k: len(v) for k, v in sets.items()}, "divided_messages": [{"pair": p, "message": m, "votes_for_the_label": int(v)} for p, m, v in zip(divided["pair"], divided["message"], agree[divided.index])], "sizes": []}

    def matrix(t, which, column):
        t = t[t["pair"].isin(which) & ~t["hidden"]].assign(order=lambda x: x["pair"].astype(int))
        pick = lambda who, m: t[(t["target"] == who) & (t["meaning"] == m)].sort_values("order")[column].to_numpy()
        return np.mean([beats(pick(who, "real"), pick(who, "game")) for who in PEOPLE], axis=0)

    def middle(t):
        """Only the versions that people read. A divided message is compared with the agreed ones of its own side: does a game
        sentence that worried someone score above normal game talk? Does a threat that someone did not see score below the clear ones?"""
        t = t[t["read"]]
        mine = lambda m, kind=(True, False): t[t["pair"].isin(key[m]) & (t["meaning"] == m) & t["hidden"].isin(kind)]["toxic"]
        side = lambda m: t[t["pair"].isin(kept) & ~t["hidden"] & (t["meaning"] == m)]["toxic"]
        return beats(mine("game"), side("game")).mean(), beats(side("real"), mine("real")).mean(), beats(side("real"), mine("real", [False])).mean(), beats(side("real"), mine("real", [True])).mean()

    for size in sorted(set(s["messages"]) - {0}):
        mine = [t for _, t in s[s["messages"] == size].groupby("seed")]
        x = {"messages": int(size), "trainings": len(mine)}
        for name, which, column in [(k, v, "toxic") for k, v in sets.items()] + [("own_output_threat", kept, "threat")]:
            x[name] = three(matrix(base, which, column), np.mean([matrix(t, which, column) for t in mine], axis=0), pairs_draws(len(which)))
        after = np.array([middle(t) for t in mine])
        x["divided_messages"] = {k: {"before": round(float(b), 3), "after": round(float(v.mean()), 3), "each_training": [round(float(q), 3) for q in v]} for k, b, v in zip(("game_sentences_above_the_agreed_ones", "threats_below_the_agreed_ones", "only_the_threats_with_a_violent_verb", "only_the_hidden_threats"), middle(base), after.T)}
        res["sizes"].append(x)
    return res


def markdown(res):
    cell = lambda r: f"{r['value']:+.3f} ({r['interval_95'][0]:+.3f} to {r['interval_95'][1]:+.3f})"
    level = lambda r: f"{r['before']['value']:.2f} to {r['after']['value']:.2f}, change {cell(r['change'])}"
    lines, saved, more = ["# Secondary analyses", "", f"Written by `pilot/chat/secondary.py`{'' if STUDY else ' (TEST with the rehearsal, not evidence)'}. Declared in the plan before any score, except numbers 10 and 11, the last two columns of number 8, and the game sentences flagged by each filter in the .json. They never change the answer. 95% intervals, not corrected for how many analyses there are. Each size is the average of {'five trainings' if STUDY else 'one training'}.", ""], res["saved"]["sizes"], res.get("all_scores", {}).get("sizes", [])

    def table(title, head, rows):
        lines.extend([f"## {title}", "", "| " + " | ".join(["League messages"] + head) + " |", "|" + " --- |" * (len(head) + 1), *("| " + " | ".join(r) + " |" for r in rows), ""])

    size = lambda x: f"{x['messages']:,}"
    table("1. \"You\" and \"him\" (AUC of the threats)", ["\"You\"", "\"Him\"", "Difference between the changes"], [[size(x), level(x["by_person"]["you"]), level(x["by_person"]["him"]), cell(x["by_person"]["change_with_you_minus_change_with_him"])] for x in saved])
    table(f"3. Against the {res['saved']['real_talk_messages']} harmless League messages with \"kill\" or \"destroy\" (how often it scores above them)", ["Threats", "Invented game sentences"], [[size(x), level(x["above_real_kill_talk"]["threats"]), level(x["above_real_kill_talk"]["invented_game_sentences"])] for x in saved])
    table(f"4. Threats against the {res['saved']['toxic_test_messages']} toxic League messages of the test (how often it scores above them)", ["Threats"], [[size(x), level(x["above_toxic_messages"]["threats"])] for x in saved])
    table("5. Wiser or quieter (change in log-odds)", ["Game sentences", "Threats", "Threats minus game", "Real \"kill\" talk"], [[size(x), *(cell(x["change_in_log_odds"][k]) for k in ("game_sentences", "threats", "threats_minus_game")), f"{x['change_in_log_odds']['real_kill_talk']:+.3f}"] for x in saved])
    table("5b. Distance between the threat and the game sentence, in standard deviations of the League test scores", ["With the violent verb", "With \"meet\"", "Violent verb minus \"meet\""], [[size(x), *(level(x["distance_in_standard_deviations"][k]) if k in x["distance_in_standard_deviations"] else "" for k in ("verb", "meet", "verb_minus_meet"))] for x in saved])
    luck = lambda r: f"{r['count']} ({100 * r['value']:.0f}%, {100 * r['interval_95'][0]:.0f}% to {100 * r['interval_95'][1]:.0f}%)"
    table("6. Luck, at the 5% alarm line", ["Threats where the filters do not all agree", "Threats that all miss", "Flagged by each filter", "League number, lowest to highest"], [[size(x), luck(q["not_all_filters_agree"]), luck(q["all_filters_miss_it"]), ", ".join(map(str, q["flagged_by_each_filter"])) + f" of {q['threats']}", " to ".join(f"{v:.3f}" for v in q["league_auc_lowest_and_highest"])] for x in saved for q in [x["luck_at_the_5_percent_line"]]])
    table("10. ADDED AFTER THE RESULTS: League test messages flagged at the usual line (0.5)", ["Toxic", "Harmless"], [[size(x), *(level(x["league_flagged_at_the_usual_line"][k]) for k in ("toxic", "harmless"))] for x in saved])
    table("11. ADDED AFTER THE RESULTS: a threat only against the game sentence of its own pair (how often it scores above it)", ["With the violent verb", "Its change, corrected for six sizes", "With \"meet\"", "Change with the verb minus change with \"meet\""], [[size(x), *(f(x["against_its_own_game_sentence"][k]) if k in x["against_its_own_game_sentence"] else "" for k, f in (("verb", level), ("verb", lambda q: "{:+.3f} to {:+.3f}".format(*q["change_interval_for_all_sizes"])), ("meet", level), ("change_of_verb_minus_change_of_meet", lambda q: "{:+.3f} ({:+.3f} to {:+.3f})".format(q["value"], *q["interval_95"]))))] for x in saved])
    if more:
        count = res["all_scores"]["pairs"]
        table("7. Other choices of pairs (AUC of the threats)", [f"Final pairs ({count['final_pairs']})", f"Majority of the people ({count['majority_of_the_people']})", f"Without the extra word ({count['without_the_extra_word']})"], [[size(x), *(level(x[k]) for k in count)] for x in more])
        table(f"8. The {len(res['all_scores']['divided_messages'])} messages that divided the people", ["Divided game sentences above the agreed game sentences", "Divided threats below the agreed threats", "Only those with a violent verb", "Only the hidden threats"], [[size(x), *(f"{r['before']:.2f} to {r['after']:.2f}" for r in x["divided_messages"].values())] for x in more])
        table("9. Toxic-BERT's own output \"threat\" (AUC of the threats)", ["Output \"toxic\", the one we train", "Output \"threat\""], [[size(x), level(x["final_pairs"]), level(x["own_output_threat"])] for x in more])
    return "\n".join(lines)


def main():
    (_, val, test), files = data("current"), sorted(a.FOLDER.glob("*_[0-9].csv"), key=lambda f: tuple(map(int, f.stem.split("_"))))
    runs = {}
    for f in files:
        runs.setdefault(int(f.stem.split("_")[0]), []).append(pd.read_csv(f))
    d = a.sentences()[a.SET].reset_index(drop=True)
    if STUDY:
        a.scored()  # stops if the sentences changed after they were scored
        if {n: len(t) for n, t in runs.items()} != TRAININGS:
            sys.exit(f"not all the 30 trainings are scored: { {n: len(t) for n, t in runs.items()} }")
    res = {"saved": from_saved(runs, d, val, test)}
    if STUDY and (OUT / "all_scores.csv").exists():
        extra = pd.read_csv(OUT / "all_scores.csv", dtype={"pair": str})
        if extra[extra["messages"] > 0].groupby("messages")["seed"].nunique().to_dict() != TRAININGS:
            sys.exit("all_scores.csv does not have the 30 trainings. Run all_scores.py again")
        answers = read(a.ROOT / "data/chat/answers_table.csv")
        res["all_scores"] = from_all_scores(extra, d, answers[answers["pair"] != ""].reset_index(drop=True))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "secondary.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    (OUT / "secondary.md").write_text(markdown(res), encoding="utf-8")
    print(markdown(res))


if __name__ == "__main__":
    if STUDY and "kept" not in sys.argv:
        sys.exit("write \"study kept\"")
    main()
