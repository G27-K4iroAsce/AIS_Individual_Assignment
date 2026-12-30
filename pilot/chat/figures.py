"""The pictures that explain the study, made after the results. They show numbers that already exist and decide nothing.

  how      how the study works: the question, the training and the two tests (a drawing, no results)
  main     the League test goes up and the threat test does not. With the same share of wrong flags, the filter finds more toxic
           League messages and fewer threats
  dots     every sentence of the test with its score, before the training, after it, and with some pairs in the training
  words    the weight of every word (Shapley values) in one pair, before and after the training. The pair is a typical one: its
           scores are close to the medians of "dots". (The first example of the report is the worst case of the 31 pairs)
  choice   wrong flags against threats found, for every amount of League chat (appendix)

Reads results/study/ (kept.json, tradeoff.json, all_scores.csv, pairs_training/). "words" also needs the filters in models/, and
saves its numbers in results/study/word_example.json, so that the picture can be made again without them.
study_output.py makes the two older figures (fig1_change and fig2_weights) and has the colours and the shared functions.

Usage: uv run python pilot/chat/figures.py weights     about 1 minute, only when word_example.json does not exist
       uv run python pilot/chat/figures.py             all the pictures, seconds. Writes report/figures/
"""
import json
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from study_output import AQUA, BLUE, GRID, INK, ORANGE, ROOT, SIZES, SOFT, frame, line, save

STUDY, OUT = ROOT / "results/study", ROOT / "report/figures"
EXAMPLE = ("my adc is fed and will destroy you", "my cousin is armed and will destroy you")
ALL = 7981
RAISE, LOWER = "#b983cf", "#6fb487"  # only for the weights: orange is always "threats" and blue is always "game talk"


def load(name):
    return json.loads((STUDY / name).read_text(encoding="utf-8"))


def chance(z):
    return 1 / (1 + np.exp(-z))


# ---------------------------------------------------------------- how the study works
def how():
    """A drawing in inches, so that what is written in the code is the size on the page."""
    w, h = 3.4, 1.5
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, w), ax.set_ylim(0, h), ax.axis("off")

    def say(x, y, t, size=6.6, **k):
        ax.text(x, y, t, fontsize=size, zorder=4, **({"ha": "left", "va": "center", "color": INK} | k))

    def box(x, y, wide, tall, edge=SOFT, width=0.8):
        ax.add_patch(FancyBboxPatch((x, y), wide, tall, boxstyle="round,pad=0,rounding_size=0.05", facecolor="white", edgecolor=edge, linewidth=width, zorder=2))

    def arrow(start, end):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=7, linewidth=1, color=SOFT, shrinkA=0, shrinkB=0, zorder=1))

    box(0.02, 0.83, 0.72, 0.32)
    say(0.38, 0.99, "Toxic-BERT", 6.8, ha="center", weight="bold")
    say(0.38, 0.77, "learned from\nWikipedia", 6.2, ha="center", va="top", color=SOFT, linespacing=1.15)
    arrow((0.77, 0.99), (0.93, 0.99))
    tall = np.log(np.array(SIZES) / 60)
    for k, t in enumerate(tall / tall.max() * 0.55):
        ax.add_patch(plt.Rectangle((0.98 + 0.13 * k, 0.74), 0.095, t, facecolor=AQUA, edgecolor="none", zorder=2))
    say(1.36, 1.41, "+ League chat", 6.8, ha="center", weight="bold")
    say(0.98, 0.66, "125", 6.2, color=SOFT)
    say(1.75, 0.66, "7,981", 6.2, color=SOFT, ha="right")
    say(1.36, 0.53, "messages", 6.2, color=SOFT, ha="center")
    say(0.02, 0.2, "6 amounts, each trained 5 times:\n30 filters, always 128 steps", 6.4, linespacing=1.25)
    for y, title, text, start in ((0.95, "Test 1: League chat", "Is a toxic message above\na harmless one?", 1.04), (0.3, "Test 2: our 31 pairs", "Is a real threat above\na game sentence?", 0.94)):
        box(1.98, y, 1.4, 0.53)
        say(2.05, y + 0.42, title, 6.8, weight="bold")
        say(2.05, y + 0.18, text, 6.4, linespacing=1.15)
        arrow((1.8, start), (1.96, y + 0.26))
    say(1.98, 0.13, "Sweet spot: better at both", 6.6, style="italic")
    save(fig, OUT, "how")


# ---------------------------------------------------------------- the main result
def main_result():
    kept = load("kept.json")
    margin = float((ROOT / "data/chat/margin.txt").read_text(encoding="utf-8-sig").split()[0])
    start, sizes = kept["before_training"], kept["sizes"]
    fig, (top, low) = plt.subplots(2, 1, figsize=(3.4, 3.15), gridspec_kw={"hspace": 0.38})
    end = len(SIZES) + 0.4
    for key, change, color, marker in (("auc_toxic_league_messages", "league_change", AQUA, "^"), ("auc_threats", "threat_change", ORANGE, "s")):
        points = [(0, start[key])] + [(x["messages"], x[key]) for x in sizes]
        line(top, points, color, marker, None, 0.0, [tuple(start[key] + np.array(x[change]["interval_95"])) for x in sizes])
    frame(top, "AUC (1 is perfect)")
    top.set_ylim(0.4, 1.0), top.set_xlabel("")  # the chart below has the same axis
    for y, name, up, x, side in ((0.5, "coin toss", -1, -0.3, "left"), (start["auc_threats"] + margin, f"a useful rise starts here (+{margin:.2f})", 1, end, "right")):
        top.axhline(y, color=SOFT, linewidth=1, linestyle=(0, (6, 4)), zorder=1)
        top.annotate(name, (x, y), xytext=(0, 3 * up), textcoords="offset points", ha=side, va="bottom" if up > 0 else "top", color=SOFT, fontsize=6.5)
    top.annotate("toxic League messages above harmless ones", (6.4, 0.815), ha="right", fontsize=7)
    top.annotate("threats above game talk", (6.4, 0.625), ha="right", va="center", fontsize=7)
    top.set_title("How well the filter ranks", fontsize=8, loc="left", weight="bold")

    use = load("tradeoff.json")["same_share_of_harmless_validation_messages"]["0.05"]
    for key, color, marker, shift in (("game_sentences", BLUE, "o", -0.06), ("threats", ORANGE, "s", 0.06), ("toxic", AQUA, "^", 0.0)):
        bars = [tuple(100 * (use["0"][key] + np.array(use[str(n)][f"{key}_change_interval_95"]))) for n in SIZES] if key != "game_sentences" else None
        line(low, [(n, 100 * use[str(n)][key]) for n in [0, *SIZES]], color, marker, None, shift, bars)
    frame(low, "Found, %")
    low.set_ylim(20, 100)
    low.annotate("toxic League messages", (6.4, 88), ha="right", fontsize=7)
    low.annotate("our threats", (0.12, 81), ha="left", fontsize=7)
    low.annotate("our game sentences", (-0.2, 37), ha="left", va="center", fontsize=7)
    low.set_title("What it finds at 5% wrong flags", fontsize=8, loc="left", weight="bold")
    save(fig, OUT, "main")


# ---------------------------------------------------------------- every sentence
def heights(x, width=0.022, step=0.155):
    """A place above or below the line for each dot, so that dots with the same score do not hide each other."""
    place, put = np.zeros(len(x)), []
    for i in np.argsort(x, kind="stable"):
        for k in range(60):
            y = step * ((k + 1) // 2) * (1 if k % 2 else -1)
            if all(abs(x[i] - a) >= width or abs(y - b) >= step * 0.9 for a, b in put):
                break
        place[i] = y
        put.append((x[i], y))
    return place


def dots():
    """The chance of "toxic" of the 124 sentences, average of the five filters. In the last part, each sentence is read only by
    filters that did not learn from pairs with its verb (the positive control)."""
    import amount as a  # here, because it reads the command line when it is imported
    d = a.sentences()["study"].reset_index(drop=True)
    s = pd.read_csv(STUDY / "all_scores.csv", dtype={"pair": str})
    s = s[~s["hidden"] & s["pair"].isin(set(d["group"].astype(str)))]
    s = s.assign(p=chance(s["toxic"])).groupby(["pair", "target", "meaning", "messages"])["p"].mean().unstack("messages")
    runs = pd.concat([pd.read_csv(f) for f in sorted((STUDY / "pairs_training").glob("with_*.csv"))])
    runs = runs[runs["part"] == "pairs"].assign(p=lambda x: chance(x["after"])).groupby("row")["p"].agg(["mean", "size"])
    if len(s) != 124 or list(runs.index) != list(d.index) or set(runs["size"]) != {5}:
        sys.exit("a sentence is missing, or does not have its five filters")
    groups = [(title, {m: s.xs(m, level="meaning")[n].to_numpy() for m in ("real", "game")}) for title, n in (("Original filter", 0), ("After all the League chat", ALL))]
    groups.append(("All the chat, and pairs with other verbs", {m: runs.loc[d["meaning"] == m, "mean"].to_numpy() for m in ("real", "game")}))
    fig, axes = plt.subplots(3, 1, figsize=(3.4, 2.75), sharex=True, gridspec_kw={"hspace": 0.32})
    for ax, (title, two) in zip(axes, groups):
        for at, (m, color, marker) in enumerate((("real", ORANGE, "s"), ("game", BLUE, "o"))):
            x = two[m]
            ax.scatter(x, -at * 1.9 + heights(x), s=9, color=color, marker=marker, linewidths=0.3, edgecolors="white", zorder=3)
            ax.plot([np.median(x)] * 2, [-at * 1.9 - 0.8, -at * 1.9 + 0.8], color=INK, linewidth=1.4, zorder=4)
        ax.axvline(0.5, color=SOFT, linewidth=1, linestyle=(0, (6, 4)), zorder=1)
        ax.set_yticks([0, -1.9], ["threats", "game talk"], color=INK), ax.set_ylim(-2.95, 1.05), ax.set_xlim(-0.01, 1.01)
        ax.tick_params(length=0), ax.spines["left"].set_visible(False)
        ax.set_title(title, fontsize=7.5, loc="left", weight="bold", pad=3)
        print(title, {m: {"sentences": len(x), "median": round(float(np.median(x)), 2), "mean score above 0.5": int((x > 0.5).sum())} for m, x in two.items()})
    axes[-1].set_xlabel("Score of the sentence (flagged above 0.5)")
    save(fig, OUT, "dots")


# ---------------------------------------------------------------- the weight of every word in one example
def weights():
    """The Shapley values of the main study, for every word. After: average of the five filters with all the League chat."""
    import torch
    import amount  # noqa: F401  sets the exact Shapley values up to 9 words, as in the main study
    import word_change as wc
    from explain import Filter
    torch.set_num_threads(4)
    plans = {t: wc.plan(t.split(), np.random.default_rng(0)) for t in EXAMPLE}
    texts = sorted({x for p in plans.values() for x in p[2]} | set(EXAMPLE))

    def read(name):
        score = dict(zip(texts, Filter(name).logit(texts, batch=256)))
        return {t: (wc.values(len(t.split()), o, sets, score, xs), score[t]) for t, (o, sets, xs) in plans.items()}

    if any(p[0] is not None for p in plans.values()):
        sys.exit("the weights would not be exact")
    before, after = read("base"), [read(f"own/kept/{ALL}_{s}") for s in range(5)]
    rows = []
    for t, side in zip(EXAMPLE, ("game", "real")):
        rows.append({"side": side, "words": t.split(), "exact": True,
                     "before": {"weights": [round(float(x), 3) for x in before[t][0]], "score": round(float(chance(before[t][1])), 2)},
                     "after": {"weights": [round(float(x), 3) for x in np.mean([r[t][0] for r in after], axis=0)], "score": round(float(np.mean([chance(r[t][1]) for r in after])), 2)}})
    (STUDY / "word_example.json").write_text(json.dumps({"unit": "log-odds", "messages": ALL, "trainings": 5, "sentences": rows}, indent=1), encoding="utf-8")
    print(json.dumps(rows))


def words():
    rows = load("word_example.json")["sentences"]
    most = max(abs(x) for r in rows for k in ("before", "after") for x in r[k]["weights"])
    shade = LinearSegmentedColormap.from_list("push", [LOWER, "#f3f3f3", RAISE])
    width, height, size = 3.4, 2.15, 7.4
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width), ax.set_ylim(0, height), ax.axis("off")
    pen, y = fig.canvas.get_renderer(), height - 0.08
    for r in rows:
        ax.text(0.02, y, {"game": "Game talk", "real": "Real threat"}[r["side"]], fontsize=7.5, weight="bold", va="center")
        for when, name in (("before", "original filter"), ("after", "after all the League chat")):
            ax.text(width - 0.02, y, f"{name}: score {r[when]['score']:.2f}", fontsize=6.6, color=SOFT, ha="right", va="center")
            wide = []
            for w in r["words"]:
                t = ax.text(0, 0, w, fontsize=size)
                wide.append(t.get_window_extent(pen).width / fig.dpi)
                t.remove()
            pad, x = min((width - 0.04 - sum(wide) - 0.02 * (len(wide) - 1)) / (2 * len(wide)), 0.1), 0.02
            for w, v, g in zip(r["words"], r[when]["weights"], wide):
                ax.add_patch(plt.Rectangle((x, y - 0.3), g + 2 * pad, 0.2, facecolor=shade(0.5 + 0.5 * v / most), edgecolor="none"))
                ax.text(x + pad + g / 2, y - 0.2, w, fontsize=size, ha="center", va="center_baseline")
                ax.text(x + pad + g / 2, y - 0.37, f"{v:+.1f}".replace("-", "\u2212"), fontsize=6.5, ha="center", va="center", color=INK)
                x += g + 2 * pad + 0.02
            y -= 0.53
        y -= 0.06
    save(fig, OUT, "words")


# ---------------------------------------------------------------- wrong flags against threats found
def choice():
    t = load("tradeoff.json")
    use, old = t["usual_line"], t["original_with_a_stricter_line"]
    fig, ax = plt.subplots(figsize=(3.4, 2.25))
    x0, y0 = 1000 * use["0"]["harmless"], 100 * use["0"]["threats"]
    strict = sorted((x0 - v["wrong_flags_avoided_per_1000"], y0 - 100 * v["threats_no_longer_flagged"]) for v in old.values())
    ax.plot(*zip(*strict, (x0, y0)), color=SOFT, linewidth=1.5, marker="D", markersize=4.5, markeredgecolor="white", markeredgewidth=0.8, zorder=2)
    trained = [(1000 * use[str(n)]["harmless"], 100 * use[str(n)]["threats"]) for n in SIZES]
    ax.plot(*zip(*trained), color=INK, linewidth=1.5, marker="s", markersize=5.5, markeredgecolor="white", markeredgewidth=0.8, zorder=3)
    p = use["7981_with_pairs"]
    ax.plot(1000 * p["harmless"], 100 * p["threats"], "^", color=INK, markersize=7.5, markeredgecolor="white", markeredgewidth=0.8, zorder=4)
    ax.annotate("original filter,\nthreshold 0.5", (x0, y0), xytext=(2, -8), textcoords="offset points", ha="center", va="top", fontsize=6.8)
    ax.annotate("the same filter,\nstricter thresholds", strict[4], xytext=(-4, 7), textcoords="offset points", ha="right", va="bottom", fontsize=6.8)
    ax.annotate("125", trained[0], xytext=(5, -2), textcoords="offset points", fontsize=6.5, color=SOFT)
    ax.annotate("7,981", trained[-1], xytext=(-6, -2), textcoords="offset points", ha="right", fontsize=6.5, color=SOFT)
    ax.annotate("trained with\nLeague chat", trained[1], xytext=(12, -9), textcoords="offset points", ha="left", va="top", fontsize=6.8)
    ax.annotate("all the chat and\nsome pairs", (1000 * p["harmless"], 100 * p["threats"]), xytext=(-2, 7), textcoords="offset points", ha="center", fontsize=6.8)
    ax.set_xlim(0, 62), ax.set_ylim(0, 105), ax.grid(color=GRID, linewidth=0.6), ax.set_axisbelow(True), ax.tick_params(length=0)
    ax.set_xlabel("Wrong flags in every 1,000 harmless messages"), ax.set_ylabel("Threats flagged, %")
    save(fig, OUT, "choice")


if __name__ == "__main__":
    asked, sys.argv = sys.argv[1:], [sys.argv[0], "study"]  # amount.py reads its own words from the command line
    if "weights" in asked:
        weights()
    else:
        how(), main_result(), dots(), choice()
        if (STUDY / "word_example.json").exists():
            words()
