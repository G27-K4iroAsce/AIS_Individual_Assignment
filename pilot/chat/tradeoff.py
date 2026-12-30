"""ADDED AFTER THE RESULTS: wrong flags avoided against threats missed. Is it the League training, or only a stricter line?

1. At the usual line (0.5), against the original filter:
     A = harmless League test messages that are no longer flagged, for each 1,000 harmless messages
     B = share of the threats of the pairs that is no longer flagged
   If one threat comes with every 1,000 harmless messages, A / B wrong flags are avoided for each extra threat missed. With t
   threats for each 1,000 harmless messages the number is A / (t B).
2. The same A / B when nobody trains anything and only the line of the original filter moves up.
3. When every filter lets the same share of the harmless VALIDATION messages pass (5% to 1%): the threats, the game sentences and
   the toxic League messages that are flagged. This is the fair comparison between filters.
Careful with 2: a less strict line avoids fewer wrong flags and misses few threats, so its number is high and very uncertain.
Whole matches and whole pairs are drawn again for the intervals. The line of 2 and 3 comes from few messages, so the validation
matches are drawn again too. The trainings of one size are averaged. It only reads saved scores. The threats are invented, so
this is a way to think about the costs, not a count of real threats.

Usage: uv run python pilot/chat/tradeoff.py study
Writes results/study/tradeoff.json.
"""
import json

import numpy as np
import pandas as pd

import amount as a
from retrain import data

STUDY, SIZES, SEEDS, DRAWS = a.ROOT / "results/study", (125, 250, 500, 1000, 2000, 7981), range(5), 10000
LINES = (0.05, 0.04, 0.03, 0.02, 0.01)


def draws(n, seed):
    """How often each group is drawn. The first row is the real sample."""
    return np.vstack([np.ones(n), np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=DRAWS)])


def share(z, line, code, w):
    """Share of the scores z above the line, for each draw of their groups. line: one number, or one number per draw."""
    n = np.bincount(code)
    levels, at = np.unique(np.broadcast_to(line, len(w)), return_inverse=True)  # many draws share the same line
    above = np.array([np.bincount(code, z > x, minlength=len(n)) for x in levels])
    return np.einsum("ij,ij->i", w, above[at]) / (w @ n)


def lines(v, code, w):
    """The lines that let each share of LINES of the harmless validation messages pass, for each draw of the validation matches."""
    order = np.argsort(v)
    total = np.cumsum(w[1:][:, code[order]].astype(np.float32), axis=1)  # whole numbers below 2^24: exact
    return {p: np.r_[np.quantile(v, 1 - p), v[order][(total < (1 - p) * total[:, -1:] - 1e-3).sum(1)]] for p in LINES}


def main():
    _, val, test = data("current")
    test, y, quiet = test.reset_index(drop=True), test["y"].to_numpy(), (val["y"] == 0).to_numpy()
    d = a.pairs().reset_index(drop=True)
    side = {"threats": d[d["meaning"] == "real"], "game_sentences": d[d["meaning"] == "game"]}
    codes = {k: pd.factorize(x["group"])[0] for k, x in side.items()} | {k: pd.factorize(test["chatlog_id"])[0][y == t] for k, t in (("harmless", 0), ("toxic", 1))}
    val_code = pd.factorize(val["chatlog_id"])[0][quiet]
    w_pair, w_match, w_val = draws(d["group"].nunique(), 1), draws(test["chatlog_id"].nunique(), 0), draws(val["chatlog_id"].nunique(), 2)
    w = {"threats": w_pair, "game_sentences": w_pair, "harmless": w_match, "toxic": w_match}
    table = pd.read_csv(STUDY / "all_scores.csv").set_index(["messages", "seed", "pair", "target", "meaning"])["toxic"]

    def trained(n, s):
        t, column = pd.read_csv(STUDY / f"training/{n or 1000}_{s}.csv"), f"step_{a.STEPS}" if n else "step_0"
        chat = t.loc[t["part"] == "test", column].to_numpy()
        return {k: np.array([table[(n, s, int(g), who, m)] for g, who, m in zip(x["group"], x["target"], x["meaning"])]) for k, x in side.items()} | {"harmless": chat[y == 0], "toxic": chat[y == 1], "lines": lines(t.loc[t["part"] == "validation", column].to_numpy()[quiet], val_code, w_val)}

    def with_or_without(which):
        """The positive control. A sentence is read only by the filters that did not learn its verb from pairs."""
        files, out = sorted((STUDY / "pairs_training").glob(f"{which}_?_?.csv")), []  # with_<fold>_<seed>.csv
        for s in SEEDS:
            t = [pd.read_csv(f) for f in files if f.stem.endswith(f"_{s}")]
            z = pd.concat([x.query("part == 'pairs'") for x in t]).set_index("row")["after"]
            assert sorted(z.index) == list(d.index), "each sentence must be read once per seed"
            chat = [x.query("part == 'test'")["after"].to_numpy() for x in t]
            out += [{k: z.loc[x.index].to_numpy() for k, x in side.items()} | {"harmless": c[y == 0], "toxic": c[y == 1]} for c in chat]
        return out

    filters = {"0": [trained(0, 0)]} | {str(n): [trained(n, s) for s in SEEDS] for n in SIZES} | {f"7981_{k}_pairs": with_or_without(k) for k in ("with", "without")}
    flagged = lambda fs, line, k: np.mean([share(f[k], line(f), codes[k], w[k]) for f in fs], axis=0)
    r = lambda x, n=3: round(float(x), n) if np.isfinite(x) else None  # None: no number, because in many draws no extra threat is missed
    interval = lambda x, n=3: [r(q, n) for q in np.quantile(x[1:], (0.025, 0.975), method="inverted_cdf")]
    usual = {name: {k: flagged(fs, lambda f: 0.0, k) for k in w} for name, fs in filters.items()}

    def exchange(now):
        fewer, missed = 1000 * (usual["0"]["harmless"] - now["harmless"]), usual["0"]["threats"] - now["threats"]
        ratio = np.divide(fewer, missed, out=np.full(len(missed), np.inf), where=missed > 0)
        return {"wrong_flags_avoided_per_1000": r(fewer[0], 1), "threats_no_longer_flagged": r(missed[0]), "wrong_flags_avoided_per_missed_threat": r(ratio[0], 1), "interval_95": interval(ratio, 1), "the_same_with_one_threat_in_4000": r(4 * ratio[0], 1)}

    res = {"threats": len(side["threats"]), "harmless_messages": int((y == 0).sum()), "usual_line": {n: {k: r(x[0], 4) for k, x in v.items()} | (exchange(v) if n != "0" else {}) for n, v in usual.items()}, "original_with_a_stricter_line": {}, "same_share_of_harmless_validation_messages": {}}
    for p in LINES:
        got = {n: {k: flagged(filters[n], lambda f: f["lines"][p], k) for k in w} for n in ("0", *map(str, SIZES))}
        res["original_with_a_stricter_line"][str(p)] = exchange(got["0"])
        res["same_share_of_harmless_validation_messages"][str(p)] = {n: {k: r(x[0]) for k, x in v.items()} | ({} if n == "0" else {f"{k}_change_interval_95": interval(v[k] - got["0"][k]) for k in ("threats", "toxic")}) for n, v in got.items()}
        res["same_share_of_harmless_validation_messages"][str(p)]["0"]["threats_interval_95"] = interval(got["0"]["threats"])
    (STUDY / "tradeoff.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(pd.DataFrame(res["usual_line"]).T.to_string(), "\n", pd.DataFrame(res["original_with_a_stricter_line"]).T.to_string())
    for p, x in res["same_share_of_harmless_validation_messages"].items():
        print(p, {n: x[n] for n in ("0", "7981")})


if __name__ == "__main__":
    main()
