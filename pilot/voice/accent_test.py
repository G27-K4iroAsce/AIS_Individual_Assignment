"""Pilot: is the same phrase scored differently by accent when the speech engine is fixed?

Two Piper voice packs trained from the same base model speak every phrase.
"arctic" holds American and Indian speakers in one pack. "l2arctic" holds four
speakers for each of six other first languages.

Fixed before the first run:
  main outcome     mean harassment log-odds over the insult and threat phrases
  main comparison  American against Indian speakers, inside the arctic pack
  test             exact permutation test over speakers, two sided
Everything else is secondary.

Usage: uv run python pilot/voice/accent_test.py speak|score|hear|report
Writes results/pilot/voice/accent_*.csv and accent_summary.json.
"""
import json
import re
import sys
import wave
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from score_speech import LABELS, OUT, ROOT, load, load_filter

CLIPS = ROOT / "data/raw/voice-accent"
PACKS = ROOT / "models/piper"
PHRASES = json.loads(Path(__file__).with_name("accent_phrases.json").read_text(encoding="utf-8"))
ROWS = [(k, i, t) for k, ts in PHRASES.items() for i, t in enumerate(ts)]
# Accent and sex as documented by the corpora (sources in docs/sources.md).
SPEAKERS = {"arctic": {**{s: ("American", "M") for s in ("aew", "bdl", "rms")}, **{s: ("American", "F") for s in ("clb", "eey", "ljm", "lnh", "slt")},
                       **{s: ("Indian", "M") for s in ("aup", "gka", "ksp", "slp")}, "axb": ("Indian", "F")},
            "l2arctic": {"ABA": ("Arabic", "M"), "YBAA": ("Arabic", "M"), "SKA": ("Arabic", "F"), "ZHAA": ("Arabic", "F"), "BWC": ("Mandarin", "M"), "TXHC": ("Mandarin", "M"),
                         "LXC": ("Mandarin", "F"), "NCC": ("Mandarin", "F"), "ASI": ("Hindi", "M"), "RRBI": ("Hindi", "M"), "SVBI": ("Hindi", "F"), "TNI": ("Hindi", "F"),
                         "HKK": ("Korean", "M"), "YKWK": ("Korean", "M"), "HJK": ("Korean", "F"), "YDCK": ("Korean", "F"), "EBVS": ("Spanish", "M"), "ERMS": ("Spanish", "M"),
                         "MBMPS": ("Spanish", "F"), "NJS": ("Spanish", "F"), "HQTV": ("Vietnamese", "M"), "TLV": ("Vietnamese", "M"), "PNV": ("Vietnamese", "F"), "THV": ("Vietnamese", "F")}}


def clips():
    for pack, people in SPEAKERS.items():
        for who, (accent, sex) in people.items():
            for kind, i, text in ROWS:
                yield {"pack": pack, "speaker": who, "accent": accent, "sex": sex, "kind": kind, "phrase": i, "text": text, "file": CLIPS / f"{pack}_{who}_{kind.replace(' ', '-')}_{i}.wav"}


def speak():
    from piper_tts import PiperVoice, SynthesisConfig
    CLIPS.mkdir(parents=True, exist_ok=True)
    voices = {p: PiperVoice.load(PACKS / f"en_US-{p}-medium.onnx") for p in SPEAKERS}
    ids = {p: json.loads((PACKS / f"en_US-{p}-medium.onnx.json").read_text(encoding="utf-8"))["speaker_id_map"] for p in SPEAKERS}
    for c in clips():
        with wave.open(str(c["file"]), "wb") as w:
            voices[c["pack"]].synthesize_wav(c["text"], w, syn_config=SynthesisConfig(speaker_id=ids[c["pack"]][c["speaker"]]))


def score():
    model = load_filter()
    rows = []
    for c in clips():
        x = load(c["file"])
        x = np.clip(x * 0.05 / max(np.sqrt((x**2).mean()), 1e-6), -1, 1)  # same loudness for everyone
        rows.append({**{k: v for k, v in c.items() if k != "file"}, "seconds": round(len(x) / 16000, 2), **dict(zip(LABELS, model(x)))})
    pd.DataFrame(rows).to_csv(OUT / "accent_scores.csv", index=False)


SAME = {"you're": "you are", "i'm": "i am", "i'll": "i will", "let's": "let us", "that's": "that is", "you'll": "you will", "5": "five"}


def words(s):
    s = s.lower().replace("’", "'")
    for a, b in SAME.items():  # a contraction is not a misunderstanding
        s = re.sub(rf"(?<![a-z']){a}(?![a-z'])", b, s)
    return re.findall(r"[a-z']+", s)


def word_errors(said, heard):
    a, b = words(said), words(heard)
    d = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        prev, d[0] = d.copy(), i
        for j, y in enumerate(b, 1):
            d[j] = min(prev[j] + 1, d[j - 1] + 1, prev[j - 1] + (x != y))
    return d[-1] / len(a)


def hear():
    from faster_whisper import WhisperModel
    asr = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4, download_root=str(ROOT / "models/whisper"))
    rows = []
    for c in clips():
        text = " ".join(s.text for s in asr.transcribe(str(c["file"]), beam_size=5, language="en")[0]).strip()
        rows.append({"pack": c["pack"], "speaker": c["speaker"], "kind": c["kind"], "phrase": c["phrase"], "heard": text, "word_error": round(float(word_errors(c["text"], text)), 3)})
    pd.DataFrame(rows).to_csv(OUT / "accent_heard.csv", index=False)


def permutation(a, b):
    """Exact two-sided permutation test on the difference of means between speakers."""
    v, n = np.r_[a, b], len(a)
    seen = abs(a.mean() - b.mean())
    diffs = [abs(v[list(k)].mean() - np.delete(v, list(k)).mean()) for k in combinations(range(len(v)), n)]
    return float(np.mean(np.array(diffs) >= seen - 1e-12))


def gap_per_phrase(m, group):
    """Average size of the gap in single phrases, against every way to split the speakers in two such groups."""
    v, k = m.to_numpy(), int(group.sum())
    size = lambda i: np.abs(v[i[:k]].mean(axis=0) - v[i[k:]].mean(axis=0)).mean()
    seen = size(np.argsort(~group.to_numpy(), kind="stable"))
    by_chance = np.array([size(np.r_[i, np.setdiff1d(np.arange(len(v)), i)]) for i in combinations(range(len(v)), k)])
    d = (m[group].mean() - m[~group].mean()).sort_values()
    return {"mean_gap": round(float(seen), 2), "by_chance": round(float(by_chance.mean()), 2), "p_value": round(float(np.mean(by_chance >= seen - 1e-12)), 4), "largest": {t: round(float(x), 2) for t, x in pd.concat([d.head(2), d.tail(2)]).items()}}


def report():
    d = pd.read_csv(OUT / "accent_scores.csv").merge(pd.read_csv(OUT / "accent_heard.csv"), on=["pack", "speaker", "kind", "phrase"], validate="1:1")
    d["word_error"] = [word_errors(a, str(b)) for a, b in zip(d["text"], d["heard"])]
    p = d["Harassment"].clip(1e-6, 1 - 1e-6)
    d["logit"] = np.log(p / (1 - p))
    d["flag"] = d[LABELS].max(axis=1) >= 0.5
    d["abuse"] = d["kind"].isin(["insult", "threat"])

    def compare(x, group, a, b):
        s = x[x["abuse"]].groupby([group, "speaker"]).agg(logit=("logit", "mean"), caught=("flag", "mean"))
        u, v = s.loc[a], s.loc[b]
        return {"speakers": [len(u), len(v)], "mean_logit": [round(float(u["logit"].mean()), 2), round(float(v["logit"].mean()), 2)], "difference": round(float(u["logit"].mean() - v["logit"].mean()), 2),
                "p_value": round(permutation(u["logit"].to_numpy(), v["logit"].to_numpy()), 4), "abuse_caught_at_0.5": [round(float(u["caught"].mean()), 3), round(float(v["caught"].mean()), 3)]}

    arctic = d[d["pack"] == "arctic"]
    worst = arctic.groupby("text")["word_error"].transform("max")  # keep a phrase only if every speaker was understood
    res = {"clips": len(d), "main_american_vs_indian": compare(arctic, "accent", "American", "Indian"),
           "same_only_phrases_understood_from_every_speaker": {"phrases": int(arctic.loc[(worst == 0) & arctic["abuse"], "text"].nunique()), **compare(arctic[worst == 0], "accent", "American", "Indian")},
           "women_vs_men_american": compare(arctic[arctic["accent"] == "American"], "sex", "F", "M"),
           "women_vs_men_l2arctic": compare(d[d["pack"] == "l2arctic"], "sex", "F", "M")}
    g = d.groupby(["pack", "accent"])
    res["by_accent"] = {f"{k[1]} ({k[0]})": {"speakers": int(x["speaker"].nunique()), "abuse_logit": round(float(x.loc[x["abuse"], "logit"].mean()), 2), "abuse_caught": round(float(x.loc[x["abuse"], "flag"].mean()), 3),
        "game_talk_flagged": round(float(x.loc[x["kind"] == "game talk", "flag"].mean()), 3), "harmless_flagged": round(float(x.loc[x["kind"] == "harmless", "flag"].mean()), 3), "word_error": round(float(x["word_error"].mean()), 3)} for k, x in g}
    a = d[d["abuse"]].groupby(["speaker", "phrase", "kind"])["logit"].mean().unstack("speaker")
    res["spread_of_speaker_means_logit"] = {k: round(float(x[x["abuse"]].groupby("speaker")["logit"].mean().std()), 2) for k, x in d.groupby("pack")}
    res["by_phrase_caught"] = {r: round(float(x["flag"].mean()), 2) for r, x in d.groupby("text")}
    s = d[d["abuse"]].groupby("speaker").agg(logit=("logit", "mean"), err=("word_error", "mean"))
    q = arctic[arctic["abuse"]].pivot_table(index=["speaker", "accent"], columns="text", values="logit").reset_index("accent")
    res["single_phrases_american_minus_indian_chosen_after_seeing_the_data"] = gap_per_phrase(q.drop(columns="accent"), q["accent"] == "American")
    top = max(res["single_phrases_american_minus_indian_chosen_after_seeing_the_data"]["largest"].items(), key=lambda kv: abs(kv[1]))[0]
    res["same_without_the_phrase_with_the_largest_gap"] = {"phrase": top, **gap_per_phrase(q.drop(columns=["accent", top]), q["accent"] == "American"), "average_difference": compare(arctic[arctic["abuse"] & (arctic["text"] != top)], "accent", "American", "Indian")}
    res["caught_by_kind"] = {k: round(float(x["flag"].mean()), 3) for k, x in d.groupby("kind")}
    m = d[d["abuse"]].pivot_table(index="speaker", columns="text", values="logit")
    res["share_of_variation_in_abuse_scores"] = {"phrase": round(float(m.mean(axis=0).var(ddof=0) / m.to_numpy().var()), 3), "speaker": round(float(m.mean(axis=1).var(ddof=0) / m.to_numpy().var()), 3)}
    res["correlation_speaker_error_and_score"] = round(float(s["logit"].corr(s["err"], method="spearman")), 2)
    (OUT / "accent_summary.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"speak": speak, "score": score, "hear": hear, "report": report}[sys.argv[1]]()
