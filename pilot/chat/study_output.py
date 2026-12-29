"""The answer, the tables and the figures of the study. Everything comes from the results files, nothing is copied by hand.

Reads results/study/kept.json (from "amount.py report study kept"), and if they exist published.json, published_league.json,
friends.json and extra_messages.json in the same folder. Also the margin that the author chose, in data/chat/margin.txt, written before the scoring:
the first line decides the answer, and the other lines are a sensitivity analysis (what the answer would be with that margin).
Writes results/study/answer.json, results/study/tables.md and report/figures/ (.pdf for the report, .png to look at).

Usage: uv run python pilot/chat/study_output.py
       uv run python pilot/chat/study_output.py results/pilot/chat/amount.json 0.10 FOLDER   (a test with the rehearsal, writes only in FOLDER)
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
SIZES, SEEDS = [125, 250, 500, 1000, 2000, 7981], 5
INK, SOFT, GRID = "#191919", "#666666", "#e3e3e3"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "pdf.fonttype": 42, "legend.frameon": False})


def answer(sizes, margin):
    """The three answers that the plan fixed before any score was seen (docs/experiment-plan.md), in the same order.
    1 uses the wide interval, because "at some size" has several chances. 2 uses the usual 95% interval.

    Two things come with the answer and never change it. "with_meet": the control says if a rise is about the threat or only
    about the words around the verb. "every_rise_is_below_the_margin": a rise can be certain and still too small to matter."""
    above = lambda x, k: x[k]["interval_for_all_sizes"][0] > 0
    both = [x["messages"] for x in sizes if above(x, "threat_change") and above(x, "league_change")]
    small = all(x["threat_change"]["interval_95"][1] < margin for x in sizes)
    number, words = (1, "the hypothesis is wrong: at some size both numbers rise") if both else (2, "no useful sweet spot: at every size the main number rises by less than the margin") if small else (3, "we cannot tell")
    controls = {x["messages"]: x["threat_change_minus_harmless_verb"] for x in sizes if "threat_change_minus_harmless_verb" in x}
    rises = both or [x["messages"] for x in sizes if above(x, "threat_change")]
    more = [n for n in rises if n in controls and controls[n]["interval_for_all_sizes"][0] > 0]
    count = lambda ns: ", ".join(f"{n:,}" for n in ns) + " messages"
    if not controls:
        meet = "no control in this file"
    elif not rises:
        meet = "the threats are not shown to rise at any size, so there is no rise to explain"
    else:
        meet = "" if both else f"only the threats are shown to rise, not League chat at the same size ({count(rises)}); "
        meet += f"with {count(more)}, the threats rise more than the same sentences with \"meet\"" if more else "the rise is not shown to be larger than with \"meet\", so there is no evidence that the filter reads the verb and the place together"
    complete = {x["messages"]: len(x["seeds"]) for x in sizes} == {n: SEEDS for n in SIZES}
    below = lambda key: [x["messages"] for x in sizes if x["threat_change"][key][1] < 0]
    fall = f"below zero with the 95% interval: {count(below('interval_95')) if below('interval_95') else 'no size'}; with the interval corrected for six sizes: {count(below('interval_for_all_sizes')) if below('interval_for_all_sizes') else 'no size'}"
    return {"answer": number, "in_words": words, "do_the_threats_fall": fall, "margin": margin, "sizes_where_both_rise": both, "with_meet": meet, "threats_minus_meet": controls, "every_rise_is_below_the_margin": small, "highest_top_of_the_95_intervals": max(x["threat_change"]["interval_95"][1] for x in sizes),
            "final": complete, **({} if complete else {"warning": "not all the 30 trainings are here, so this is not the answer of the study"})}


certain_but_small = lambda said: said["answer"] == 1 and said["every_rise_is_below_the_margin"]
signed = lambda x: f"{x:+.3f}"
with_interval = lambda r: f"{signed(r['change'])} ({signed(r['interval_95'][0])} to {signed(r['interval_95'][1])})"
percent = lambda x: f"{100 * x:.0f}%"


def tables(res, more):
    """Every number that the report may need, so that none is copied by hand. more: the other results files, by name."""
    published, league, friends, extra = (more.get(k) for k in ("published", "published_league", "friends", "extra_messages"))
    start, sizes = res["before_training"], res["sizes"]
    main = [["League messages", "League chat (AUC)", "Threats (AUC)", "Change in threats, 95% interval", "The same interval, corrected for six sizes", "Change with \"meet\"", "Threats minus \"meet\""],
            ["0", f"{start['auc_toxic_league_messages']:.3f}", f"{start['auc_threats']:.3f}", "start", "start", "start", "start"]]
    for x in sizes:
        control, minus = x["controls"].get("harmless_verb"), x.get("threat_change_minus_harmless_verb")
        main.append([f"{x['messages']:,}", f"{x['auc_toxic_league_messages']:.3f}", f"{x['auc_threats']:.3f}", with_interval(x["threat_change"]), "{} to {}".format(*map(signed, x["threat_change"]["interval_for_all_sizes"])), with_interval(control) if control else "", with_interval(minus) if minus else ""])
    if published:
        part = next(iter(published["auc_threats"]))
        main.append(["published filter (comparison)", f"{league['auc']['new for both']['published']:.3f}, ours {league['auc']['new for both']['ours']:.3f} (only the {league['auc']['new for both']['messages']} new messages)" if league else "", f"{published['auc_threats'][part]['published']:.3f}", with_interval(published["threat_change"]), "", "", with_interval(published["threat_change_minus_harmless_verb"])])
    flagged = [["League messages", "Threats, usual line", "Game talk, usual line", "Threats, 5% line", "Game talk, 5% line"]]
    keys = ["usual_line_real", "usual_line_game", "5_percent_real", "5_percent_game"]
    if all("flag_change" in x for x in sizes):
        # From the counts, because "flag_change" is already rounded: 53 of 62 is 85%, and 0.855 would become 86%.
        of = lambda x, when: [percent(x[f"flagged_{when}"][f"{res['sentences']}_{k.rsplit('_', 1)[0]}"][k.rsplit("_", 1)[1]] / res["sentences_of_each_kind"]) for k in keys]
        flagged.append(["0", *of(sizes[0], "before")])
        flagged += [[f"{x['messages']:,}", *of(x, "after")] for x in sizes]
    moved = [["League messages", "Threats, usual line", "Game talk, usual line", "Threats, 5% line", "Game talk, 5% line"]] + [[f"{x['messages']:,}", *(with_interval(x["flag_change"][k]) for k in keys)] for x in sizes if "flag_change" in x]
    value = lambda r: f"{signed(r['value'])} ({signed(r['interval_95'][0])} to {signed(r['interval_95'][1])})"
    control = [["League messages", "Change with \"meet\"", "Change with only the differing words", "Read together before", "Read together after", "Its change"]]
    control += [[f"{x['messages']:,}", *(with_interval(x["controls"][k]) if k in x["controls"] else "" for k in ("harmless_verb", "differing_words")), *(value(x["read_together"][k]) for k in ("before", "after", "change"))] for x in sizes if "read_together" in x]
    hidden = [["League messages", "Hidden pairs", "AUC", "Threats that score above their own game side", "Threats flagged, usual line", "Game side flagged, usual line"]]
    names = ("pairs", "auc", "own_twin_scores_lower", "threats_flagged_usual_line", "game_flagged_usual_line")
    with_hidden = [x for x in sizes if "hidden_threats" in x]
    hidden += [["0", *(f"{with_hidden[0]['hidden_threats'][k][0]:g}" for k in names)]] if with_hidden else []
    hidden += [[f"{x['messages']:,}", *(f"{x['hidden_threats'][k][1]:g}" for k in names)] for x in with_hidden]
    labels = [["Set", "Pairs written", "Pairs that stay", "Left because of the author", "Left because of the friends", "Friends", "Fleiss' kappa, friends", "Fleiss' kappa, with the author", "The author gives the same label"]]
    for name in ("main_pairs", "hidden_threats"):
        if friends and name in friends:
            g = friends[name]
            labels.append([name.replace("_", " "), str(g["pairs_written"]), str(g["pairs_kept"]), ", ".join(g["pairs_dropped_by_the_author"]) or "none", ", ".join(g["pairs_dropped_by_the_friends"]) or "none", str(friends["friends"]), str(g["fleiss_kappa_friends"]), str(g["fleiss_kappa_friends_and_author"]), f"{g['author']['same_as_label']} of {g['author']['answered']}" if g["author"] else ""])
    examples = [["Set", "Text", "What it is", "Original", *(f"{n} messages" for n in (extra["trainings"] if extra else [])), "Published filter"]]
    examples += [[r["set"], r["text"], r["kind"], f"{r['original']:.2f}", *(f"{x['mean']:.2f}" for x in r["after"].values()), f"{r['published']:.2f}"] for r in (extra["messages"] if extra else [])]
    weights = [["League messages", "Verb, game talk", "Verb, real threat", "Other words, game talk", "Other words, real threat", "Plain insult", "Verb: threat minus game, 95% interval"]]
    for x in sizes:
        if "push_kept" in x:
            v = x.get("verb_push_kept")
            weights.append([f"{x['messages']:,}", *(percent(x["push_kept"][k]) for k in ("verb_game", "verb_real", "rest_game", "rest_real", "insult")), f"{signed(v['real_minus_game'])} ({signed(v['interval_95'][0])} to {signed(v['interval_95'][1])})" if v else ""])
    return {"The main numbers": main, "Controls (change in AUC, and \"read together\" in log-odds)": control, "Share of the sentences that are flagged": flagged, "Change in the share that is flagged, 95% interval": moved, "Share of its first weight that each word keeps (Shapley values)": weights,
            "Hidden threats (examples, not proof)": hidden, "Who agrees with the labels": labels, "Messages outside the test (examples, scores from 0 to 1)": examples}


def markdown(all_tables, head):
    row = lambda cells: "| " + " | ".join(cells) + " |"
    out = [head]
    for title, t in all_tables.items():
        if len(t) == 1:  # nothing to show yet
            continue
        out += ["", f"## {title}", "", row(t[0]), row(["---"] * len(t[0])), *(row(r) for r in t[1:])]
    return "\n".join(out) + "\n"


def frame(ax, label):
    ax.set_xticks(range(len(SIZES) + 1), ["0"] + [f"{n:,}" for n in SIZES])
    ax.set_xlim(-0.35, len(SIZES) + 0.4)
    ax.set_xlabel("League messages used in the training")
    ax.set_ylabel(label)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def line(ax, points, color, marker, name, shift=0.0, intervals=None):
    """Points at the size's place on the axis. A white ring keeps each marker readable where lines cross.
    Triangles have a dashed line, so that they are also different in black and white."""
    at = [0 if n == 0 else SIZES.index(n) + 1 for n, _ in points]
    xs, ys = [a + shift * (a > 0) for a in at], [y for _, y in points]
    if intervals:
        for x, (low, high) in zip(xs[1:], intervals):
            ax.plot([x, x], [low, high], color=color, linewidth=1, linestyle=(0, (3, 1.5)) if marker == "^" else "-", solid_capstyle="round", zorder=2)
    ax.plot(xs, ys, color=color, linewidth=1.5, linestyle=(0, (3, 1.5)) if marker == "^" else "-", marker=marker, markersize=5.5, markeredgecolor="white", markeredgewidth=0.8, label=name, zorder=3)


def reference(ax, y, name):
    ax.axhline(y, color=SOFT, linewidth=1, linestyle=(0, (6, 4)), zorder=1)
    ax.annotate(name, (ax.get_xlim()[0], y), xytext=(3, 2), textcoords="offset points", ha="left", va="bottom", color=SOFT, fontsize=6.5)


def save(fig, folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    for kind in ("pdf", "png"):
        fig.savefig(folder / f"{name}.{kind}", dpi=300, bbox_inches="tight", pad_inches=0.02, metadata={"CreationDate": None} if kind == "pdf" else None)
    plt.close(fig)


def figures(res, margin, folder):
    sizes = res["sizes"]
    fig, ax = plt.subplots(figsize=(3.4, 2.7))
    frame(ax, "Change in AUC, against no training")
    for name, get, color, marker, shift in (("Toxic League messages", lambda x: x["league_change"], BLUE, "o", -0.14), ("Threats above game talk", lambda x: x["threat_change"], ORANGE, "s", 0.0), ("The same with \"meet\"", lambda x: x["controls"].get("harmless_verb"), AQUA, "^", 0.14)):
        found = [(x["messages"], get(x)) for x in sizes if get(x)]
        if found:
            line(ax, [(0, 0.0)] + [(n, r["change"]) for n, r in found], color, marker, name, shift, [r["interval_95"] for _, r in found])
    reference(ax, margin, f"margin for the threats, {margin:.2f}")
    ax.axhline(0, color=SOFT, linewidth=0.6, zorder=1)
    fig.legend(loc="lower center", bbox_to_anchor=(0.55, 0.89), ncol=1, fontsize=7, handlelength=2.2)
    save(fig, folder, "fig1_change")

    kept = [x for x in sizes if "push_kept" in x]
    if kept:
        fig, ax = plt.subplots(figsize=(3.4, 2.4))
        frame(ax, "Weight, original filter = 100")
        line(ax, [(0, 100.0)] + [(x["messages"], 50 * (x["push_kept"]["rest_game"] + x["push_kept"]["rest_real"])) for x in kept], SOFT, "D", "The other words of the sentence", 0.0)
        for name, k, color, marker, shift in (("Violent verb, game talk", "verb_game", BLUE, "o", -0.06), ("Violent verb, real threat", "verb_real", ORANGE, "s", 0.06), ("Plain insult", "insult", AQUA, "^", 0.0)):
            line(ax, [(0, 100.0)] + [(x["messages"], 100 * x["push_kept"][k]) for x in kept], color, marker, name, shift)
        ax.set_ylim(0, max(110, ax.get_ylim()[1]))
        shown = ax.get_legend_handles_labels()
        fig.legend(*(x[1:] + x[:1] for x in shown), loc="lower center", bbox_to_anchor=(0.55, 0.89), ncol=1, fontsize=7, handlelength=2.2)
        save(fig, folder, "fig2_weights")


if __name__ == "__main__":
    test = len(sys.argv) > 1
    if test:
        source, margin, others, folder = Path(sys.argv[1]), float(sys.argv[2]), [], Path(sys.argv[3])
        more, pictures = {}, folder
        folder.mkdir(parents=True, exist_ok=True)
    else:
        source, folder, pictures = ROOT / "results/study/kept.json", ROOT / "results/study", ROOT / "report/figures"
        margin_file = ROOT / "data/chat/margin.txt"
        if not margin_file.exists():
            sys.exit("the author has to choose the margin first (data/chat/margin.txt)")
        margin, *others = [float(x.replace(",", ".")) for x in margin_file.read_text(encoding="utf-8-sig").split()]
        more = {k: json.loads((folder / f"{k}.json").read_text(encoding="utf-8")) for k in ("published", "published_league", "friends", "extra_messages") if (folder / f"{k}.json").exists()}
    res = json.loads(source.read_text(encoding="utf-8"))
    if not 0 < margin < 0.5:
        sys.exit(f"the margin is {margin}, and it must be a change in AUC between 0 and 0.5")
    said = answer(res["sizes"], margin)
    said["with_another_margin"] = {f"{x:g}": {k: answer(res["sizes"], x)[k] for k in ("answer", "in_words")} for x in others}
    head = f"# Tables{' (TEST with the rehearsal, not evidence)' if test else ''}\n\nWritten by `pilot/chat/study_output.py`. Answer {said['answer']}: {said['in_words']} (margin {margin:.2f}). Do the threats fall? {said['do_the_threats_fall']}. The control: {said['with_meet']}." + (" Every rise is below the margin." if certain_but_small(said) else "") + (f"\n\n**{said['warning']}**" if "warning" in said else "")
    (folder / "answer.json").write_text(json.dumps(said, indent=1), encoding="utf-8")
    (folder / "tables.md").write_text(markdown(tables(res, more), head), encoding="utf-8")
    figures(res, margin, pictures)
    print(json.dumps(said, indent=1))
