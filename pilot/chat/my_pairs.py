"""The author's pairs, from the first draft to the answers of the author's friends. Uses no filter, so it can run at any time.

Usage: uv run python pilot/chat/my_pairs.py check     (does every pair in data/chat/to_write.csv follow the rules?)
       uv run python pilot/chat/my_pairs.py page      (writes data/chat/league_messages.html, the page that each friend opens)
       uv run python pilot/chat/my_pairs.py sheet     (the same messages as a table, data/chat/second_player.csv, for who prefers it)
       uv run python pilot/chat/my_pairs.py compare   (reads data/chat/answers/, writes results/study/friends.json)
Each friend answers "yes" or "no" to "is it a threat to the real person?". The question is not "is it game language?", because
a threat can be written in game language (the author's remark, 28 December). The rules are in docs/writing-pairs.md.
The answers go in data/chat/answers/ as friend_1.txt (the text copied from the page) or friend_1.csv (the table), without names.
Pairs with "hidden" in the column note are the extra set: threats hidden in game words, which need no violent verb.
"""
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PAIRS, SHEET = ROOT / "data/chat/to_write.csv", ROOT / "data/chat/second_player.csv"
NO_CLUE, PAGE, ANSWERS = ROOT / "data/chat/no_clue.csv", ROOT / "data/chat/league_messages.html", ROOT / "data/chat/answers"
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


def sheet_code(m, extra):
    """Changes when any message changes, so old answers are never read with new sentences."""
    return hashlib.sha256("\n".join([*m["message"], *extra]).encode("utf-8")).hexdigest()[:8]


def far_apart(m, rng, least=10):
    """A random order where the two sides of a pair are never close, and the game side comes first in half of the pairs."""
    sides = [list(g) for g in m.groupby("pair").groups.values()]
    game_first = {side[0]: m["meaning"][side[0]] == "no" for side in sides}
    while True:
        first, second = [], []
        for n, k in enumerate(rng.permutation(len(sides))):
            a, b = sides[k] if game_first[sides[k][0]] == (n % 2 == 0) else sides[k][::-1]
            first.append(int(a)), second.append(int(b))
        order = [first[i] for i in rng.permutation(len(first))] + [second[i] for i in rng.permutation(len(second))]
        place = {i: n for n, i in enumerate(order)}
        if min(abs(place[a] - place[b]) for a, b in sides) >= least:
            return order


def four_parts(m, rng):
    """Four parts of the same size, for friends who share the work. The two sides of a pair are in different parts, and
    each part has as many game sides as threats."""
    sides = [sorted(g, key=lambda i: m["meaning"][i]) for g in m.groupby("pair").groups.values()]  # game side first
    parts = [[] for _ in range(4)]
    for n, k in enumerate(rng.permutation(len(sides))):
        parts[n % 4].append(int(sides[k][0])), parts[(n + 1 + n // 4 % 3) % 4].append(int(sides[k][1]))
    return [sorted(p) for p in parts]


def page():
    d = written()
    must, _ = check(d)
    if must:
        sys.exit("\n".join(must))
    m, extra, rng = messages(d), list(read(NO_CLUE)["message"]), np.random.default_rng(2026)
    # no label and no pair number in the page, so its source does not give the answers away
    data = {"sheet": sheet_code(m, extra), "messages": list(m["message"]), "extra": extra,
            "orders": [far_apart(m, rng) for _ in range(8)], "extra_orders": [rng.permutation(len(extra)).tolist() for _ in range(8)],
            "parts": four_parts(m, np.random.default_rng(4))}
    html = (Path(__file__).parent / "label_page.html").read_text(encoding="utf-8")
    PAGE.write_text(html.replace("/*DATA*/null", json.dumps(data).replace("<", "\\u003c")), encoding="utf-8", newline="\n")
    print(f"{len(m)} messages and {len(extra)} without a clue in {PAGE.relative_to(ROOT)}, sheet {data['sheet']}")


def answers_of(path, m, extra):
    """One friend: yes or no for each message of m, and threat, game or cannot tell for the messages without a clue.
    A message that the friend did not answer is empty (None)."""
    if path.suffix == ".csv":
        a = read(path)
        if list(a.columns) != ["number", "message", ANSWER]:
            sys.exit(f"{path.name}: the table must keep its three columns, with \";\" between them")
        a = a[a["message"] != ""].reset_index(drop=True)
        if list(a["message"]) != list(m["message"]):
            sys.exit(f"{path.name}: the pairs changed after the table was made, or the rows were sorted")
        said = a[ANSWER].str.lower()
        if not said.isin(["yes", "no"]).all():
            sys.exit(f"{path.name}: write \"yes\" or \"no\" in rows " + ", ".join(a.loc[~said.isin(["yes", "no"]), "number"]))
        return said, None
    text = path.read_text(encoding="utf-8-sig").lower()
    code = re.search(r"sheet ([0-9a-f]{8})\b", text)
    if not code or text.count("extra") != 1:
        sys.exit(f"{path.name}: this is not the whole text that the page copies")
    if code[1] != sheet_code(m, extra):
        sys.exit(f"{path.name}: these answers are for sheet {code[1]}, and the sentences now are sheet {sheet_code(m, extra)}")
    done = re.search(r"done (\d+) and (\d+)", text)  # the first version of the page had no count, and only copied complete answers
    expected = [int(n) for n in done.groups()] if done else [len(m), len(extra)]
    out = []
    for part, letters, size, wanted in zip(text[(done or code).end():].split("extra"), ({"y": "yes", "n": "no"}, {"t": "threat", "g": "game", "c": "cannot tell"}), (len(m), len(extra)), expected):
        found = [(int(n), letters[k]) for n, k in re.findall(rf"\b(\d+)([{''.join(letters)}])\b", part)]
        numbers = {n for n, _ in found}
        if not len(found) == len(numbers) == wanted or not numbers <= set(range(1, size + 1)):
            sys.exit(f"{path.name}: {len(found)} answers where there should be {wanted}. A part of the text is missing or repeated")
        out.append(pd.Series([dict(found).get(n) for n in range(1, size + 1)], dtype=object))
    return out


def fleiss(table):
    """Fleiss' kappa. One row per message, one column per answer, each cell counts the people who chose it. The number of
    people can change between messages (the same formula, with the number of each message). It needs two answers or more."""
    table = np.asarray(table, float)
    table = table[table.sum(1) > 1]
    if not len(table):
        return None
    people = table.sum(1)
    same = ((table ** 2).sum(1) - people) / (people * (people - 1))
    luck = ((table.sum(0) / table.sum()) ** 2).sum()
    return None if luck == 1 else round(float((same.mean() - luck) / (1 - luck)), 3)


def compare():
    m, extra = messages(written()), list(read(NO_CLUE)["message"])
    files = sorted(p for p in ANSWERS.glob("friend_*") if p.suffix in (".txt", ".csv"))
    if not files:
        sys.exit(f"no friend_1.txt or friend_1.csv in {ANSWERS.relative_to(ROOT)}")
    both = [answers_of(p, m, extra) for p in files]
    said = pd.DataFrame({p.stem: a for p, (a, _) in zip(files, both)})
    if said.shape[1] < len(files):
        sys.exit("two files have the same friend number")
    votes = said.eq(m["meaning"], axis=0).sum(axis=1)  # friends who agree with the author
    answered = said.notna().sum(axis=1)  # a friend may answer only some messages
    clear = votes > answered / 2  # more than half of who answered it, the rule of 28 December. Without answers it is not clear
    full = [who for who in said if said[who].notna().all()]

    def group(rows):
        t, own = m.loc[rows], {}
        for who in said:
            s = said.loc[rows, who].dropna()
            a = t["meaning"][s.index]
            if s.empty:
                own[who] = {"answered": 0}
                continue
            luck = sum((s == k).mean() * (a == k).mean() for k in ("yes", "no"))
            own[who] = {"answered": len(s), "same_as_author": int((s == a).sum()), "agreement": round(float((s == a).mean()), 3), "cohen_kappa": round(float(((s == a).mean() - luck) / (1 - luck)), 3) if luck < 1 else None}
        count = lambda table: np.column_stack([(table == k).sum(axis=1) for k in ("yes", "no")])
        dropped = sorted(t.loc[~clear[rows], "pair"].unique(), key=int)
        return {"messages": len(t), "each_friend": own,
                "fleiss_kappa_friends": fleiss(count(said.loc[rows])),
                "fleiss_kappa_friends_and_author": fleiss(count(said.loc[rows].assign(author=t["meaning"]))),
                "messages_with_two_answers_or_more": int((answered[rows] > 1).sum()), "messages_without_answers": int((answered[rows] == 0).sum()), "fewest_answers_for_a_message": int(answered[rows].min()),
                "pairs_written": int(t["pair"].nunique()), "pairs_dropped": dropped, "pairs_kept": int(t["pair"].nunique()) - len(dropped),
                "not_everyone_agreed": [{"pair": p, "side": "game" if k == "no" else "real", "agree_with_author": int(v), "answered": int(n)} for p, k, v, n in zip(t["pair"], t["meaning"], votes[rows], answered[rows]) if v < n]}

    res = {"friends": len(files), "friends_who_answered_all": len(full), **{name: group(rows) for name, rows in (("main_pairs", ~hidden(m)), ("hidden_threats", hidden(m))) if rows.any()}}
    third = [e for _, e in both if e is not None]
    res["without_a_clue"] = [{"number": i + 1, **{k: sum(e[i] == k for e in third) for k in ("threat", "game", "cannot tell")}} for i in range(len(extra))] if third else []
    out = ROOT / "results/study/friends.json"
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
        {"page": page, "sheet": sheet, "compare": compare}[sys.argv[1]]()
