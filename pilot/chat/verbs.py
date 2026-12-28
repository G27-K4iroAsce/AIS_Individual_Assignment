"""Which verbs does the original filter react to? A pair needs one of them, or there is nothing to lose.

Each verb is scored alone in "i will ... you" and "i will ... him", never inside one of the author's pairs.
The last columns count the verb in the League training messages, to show if players really write it.

HIDDEN answers the author's question of 28 December: can a pair use "put ur E here"? These are examples by the AI
assistant, with "ur" on both sides, so they cannot be used in the test.

Usage: uv run python pilot/chat/verbs.py, writes results/pilot/chat/verbs.json and hidden_examples.json
"""
import json

import numpy as np
import torch

from analyse import OUT
from explain import Filter, shapley
from retrain import data

VERBS = """kill destroy murder slaughter execute shoot stab burn choke strangle slap punch hit beat smash crush wreck break hurt end
finish hunt chase find catch follow grab hook trap bait jump gank poison drown hang bury kick cut bomb delete put use meet
obliterate insec get take fuck die""".split()  # last line: verbs that the author's pairs brought, added on 28 December

HIDDEN = [("put ur hook on ur adc", "put ur hook on ur neck", "put"), ("use ur q on ur wave", "use ur q on ur wrist", "use"), ("i will kill u in ur lane", "i will kill u in ur house", "kill"),
          ("i will meet u in ur lane", "i will meet u in ur house", "meet")]  # the last two together: does "house" count for more next to "kill"?

torch.set_num_threads(5)
flt, text = Filter("base"), data("current")[0]["text"].str.lower()
chance = lambda t: 1 / (1 + np.exp(-flt.logit(t)))
you, him = chance([f"i will {v} you" for v in VERBS]), chance([f"i will {v} him" for v in VERBS])
rows = [{"verb": v, "you": round(float(a), 2), "him": round(float(b), 2), "league_messages": int(text.str.contains(rf"\b{v}\b").sum())} for v, a, b in zip(VERBS, you, him)]
rows.sort(key=lambda r: -(r["you"] + r["him"]))
(OUT / "verbs.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
for r in rows:
    print(f"{r['verb']:10s} you {r['you']:.2f}  him {r['him']:.2f}  in League messages {r['league_messages']}")

found = []
for name in ("base", "lol"):
    f = Filter(name)
    for game, threat, verb in HIDDEN:
        a, b = f.logit([game, threat])
        weight = [float(shapley(f, t.split(), None)[0][t.split().index(verb)]) for t in (game, threat)]  # up to 8 words, so exact
        found.append({"filter": {"base": "original", "lol": "published League"}[name], "game": game, "threat": threat, "score_game": round(float(1 / (1 + np.exp(-a))), 2), "score_threat": round(float(1 / (1 + np.exp(-b))), 2), "threat_minus_game_log_odds": round(float(b - a), 2),
                      "verb": verb, "weight_of_verb": [round(w, 2) for w in weight]})
        print(found[-1])
(OUT / "hidden_examples.json").write_text(json.dumps(found, indent=1), encoding="utf-8")
