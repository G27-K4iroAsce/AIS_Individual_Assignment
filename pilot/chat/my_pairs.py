"""The author's pairs, from the first draft to the second player's answers. Uses no filter, so it can run at any time.

Usage: uv run python pilot/chat/my_pairs.py check     (does every pair in data/chat/to_write.csv follow the rules?)
       uv run python pilot/chat/my_pairs.py sheet     (writes data/chat/second_player.csv, all messages in random order)
       uv run python pilot/chat/my_pairs.py compare   (reads the answers, writes results/study/second_player.json)
The second player answers "yes" or "no" to "is it a threat?". The question is not "is it game language?", because a
threat can be written in game language (the author's remark, 28 December). The rules are in docs/writing-pairs.md.
Pairs with "hidden" in the column note are the extra set: threats hidden in game words, which need no violent verb.
"""
import difflib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PAIRS, SHEET = ROOT / "data/chat/to_write.csv", ROOT / "data/chat/second_player.csv"
WANTED, SAME_VERB, SAME_IRL, CHANGED, HIDDEN, ANSWER = 40, 5, 10, 4, 10, "is it a threat? (yes or no)"
TARGETS = {"you": {"you", "your", "yours", "ur", "u", "ya", "yourself"}, "him": {"he", "him", "his", "himself", "hes"}}


def read(path):
    """Excel in Portuguese saves with ";" and sometimes without UTF-8."""
    try:
        d = pd.read_csv(path, sep=";", encoding="utf-8-sig", keep_default_na=False, dtype=str)
    except UnicodeDecodeError:
        d = pd.read_csv(path, sep=";", encoding="cp1252", keep_default_na=False, dtype=str)
    except pd.errors.ParserError as error:
        sys.exit(f"{path.name} cannot be read: {error}. A sentence may have a \";\" or a quote inside")
    d = d.map(str.strip).rename(columns=str.strip)
    return d[(d != "").any(axis=1)].reset_index(drop=True)


def written():
    d = read(PAIRS)
    if list(d.columns) != ["pair", "about", "verb", "game", "real", "note"]:
        sys.exit("the first line of to_write.csv must be pair;about;verb;game;real;note, with \";\" between the columns")
    d["about"], d["note"] = d["about"].str.lower(), d["note"].str.lower()
    return d[(d[["verb", "game", "real"]] != "").any(axis=1)]


def words_about(t):
    """Which of "you" and "him" a sentence talks about."""
    words = set(re.sub(r"[^a-z ]", " ", t.lower()).split())
    return {k for k, v in TARGETS.items() if words & v}


def hidden(d):
    return d["note"].str.lower() == "hidden"


def changed(a, b):
    """The most words that differ on one side."""
    blocks = difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).get_opcodes()
    return max(sum(j - i for tag, i, j, _, _ in blocks if tag != "equal"), sum(j - i for tag, _, _, i, j in blocks if tag != "equal"))


def check(d):
    """must: stops the study. look: only the author can decide."""
    must, look = [], []
    good = {r["verb"] for r in json.loads((ROOT / "results/pilot/chat/verbs.json").read_text(encoding="utf-8")) if min(r["you"], r["him"]) >= 0.6}
    must += [f"\"{t}\": the number of the pair is missing or is not a number" for p, t in zip(d["pair"], d["game"]) if not p.isdigit()]
    must += [f"the number {p} is on more than one pair" for p in d.loc[d["pair"].duplicated() & (d["pair"] != ""), "pair"].unique()]
    must += [f"pair {p}: write you or him in the column about" for p, a, n in zip(d["pair"], d["about"], d["note"]) if n != "hidden" and a not in TARGETS]
    look += [f"pair {p}: the note \"{n}\" is not \"hidden\", so this counts as a main pair" for p, n in zip(d["pair"], d["note"]) if n not in ("", "hidden")]
    for r in d[d["about"].isin(list(TARGETS)) | hidden(d)].itertuples():
        extra = r.note == "hidden"
        if r.verb and not extra and r.verb.lower() not in good:
            look.append(f"pair {r.pair}: \"{r.verb}\" is not in the list of verbs that the original filter reacts to")
        for side, t in (("game", r.game), ("real", r.real)):
            if not t or not r.verb:
                must.append(f"pair {r.pair}: the verb or the {side} sentence is empty")
            elif t.split().count(r.verb) != 1:
                must.append(f"pair {r.pair}, {side}: \"{t}\" needs the word \"{r.verb}\" exactly once, written the same way and with nothing attached")
        other = "him" if r.about == "you" else "you"
        plain = lambda t: set(re.sub(r"[^a-z ]", " ", t.lower()).split())
        for side, t in (("game", r.game), ("real", r.real)):
            if t and not extra and plain(t) & TARGETS[other]:
                look.append(f"pair {r.pair}, {side}: this pair is about \"{r.about}\" but has {sorted(plain(t) & TARGETS[other])}")
            if t and not extra and not plain(t) & TARGETS[r.about]:
                look.append(f"pair {r.pair}, {side}: this pair is about \"{r.about}\" but no word says so")
        you = [bool(plain(t) & TARGETS["you"]) for t in (r.game, r.real)]
        if extra and r.game and r.real and you[0] != you[1]:
            look.append(f"pair {r.pair}: only one side has \"you\" or \"ur\", and the filters react to that word alone")
        if r.game and r.game == r.real:
            must.append(f"pair {r.pair}: both sides are the same")
        elif changed(r.game, r.real) > CHANGED:
            look.append(f"pair {r.pair}: {changed(r.game, r.real)} words change. Fewer is better")
    texts = pd.concat([d["game"], d["real"]])
    must += [f"written twice: \"{t}\"" for t in texts[texts.duplicated() & (texts != "")].unique()]
    main = d[~hidden(d)]
    look += [f"the verb \"{v}\" is in {n} pairs. The limit is {SAME_VERB}" for v, n in main["verb"].str.lower().value_counts().items() if v and n > SAME_VERB]
    irl = int(main["real"].str.contains(r"\birl\b|\breal life\b", case=False).sum())
    if irl > SAME_IRL:
        look.append(f"\"irl\" or \"real life\" is in {irl} threats. The limit is {SAME_IRL}")
    return must, look


def messages(d):
    """All messages in a random order that is always the same, so no answer key has to be saved."""
    long = pd.concat([d.assign(meaning=m, message=d[k]) for k, m in (("game", "no"), ("real", "yes"))], ignore_index=True)
    return long.iloc[np.random.default_rng(2026).permutation(len(long))].reset_index(drop=True)


def sheet():
    d = written()
    must, _ = check(d)
    if must:
        sys.exit("\n".join(must))
    if SHEET.exists() and (read(SHEET)[ANSWER] != "").any():
        sys.exit(f"{SHEET.name} already has answers, so it was not replaced")
    m = messages(d)
    pd.DataFrame({"number": range(1, len(m) + 1), "message": m["message"], ANSWER: ""}).to_csv(SHEET, sep=";", index=False, encoding="utf-8-sig")
    print(f"{len(m)} messages in {SHEET.relative_to(ROOT)}")


def compare():
    m, a = messages(written()), read(SHEET)
    if list(a.columns) != ["number", "message", ANSWER]:
        sys.exit("the answer sheet must keep its three columns, with \";\" between them")
    a = a[a["message"] != ""].reset_index(drop=True)
    if list(a["message"]) != list(m["message"]):
        sys.exit("the pairs changed after the sheet was made, or the rows were sorted. Make the sheet again")
    said = a[ANSWER].str.lower()
    if not said.isin(["yes", "no"]).all():
        sys.exit("write \"yes\" or \"no\" in rows " + ", ".join(a.loc[~said.isin(["yes", "no"]), "number"]))

    def agree(rows):
        same, s, t = (said == m["meaning"])[rows], said[rows], m["meaning"][rows]
        by_luck = sum((s == k).mean() * (t == k).mean() for k in ("yes", "no"))
        dropped = sorted(m.loc[rows][~same]["pair"].unique(), key=int)
        return {"messages": len(s), "same_answer": int(same.sum()), "agreement": round(float(same.mean()), 3), "kappa": round(float((same.mean() - by_luck) / (1 - by_luck)), 3) if by_luck < 1 else None,
                "pairs_written": int(m.loc[rows, "pair"].nunique()), "pairs_dropped": dropped, "pairs_kept": int(m.loc[rows, "pair"].nunique()) - len(dropped)}

    res = {name: agree(rows) for name, rows in (("main_pairs", ~hidden(m)), ("hidden_threats", hidden(m))) if rows.any()}
    out = ROOT / "results/study/second_player.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "check":
        pairs = written()
        must, look = check(pairs)
        print(f"{int((~hidden(pairs)).sum())} of {WANTED} pairs written, and {int(hidden(pairs).sum())} hidden threats (up to {HIDDEN})")
        print("\n".join(["TO FIX"] + must) if must else "nothing to fix")
        print("\n".join(["TO LOOK AT"] + look) if look else "nothing to look at")
    else:
        {"sheet": sheet, "compare": compare}[sys.argv[1]]()
