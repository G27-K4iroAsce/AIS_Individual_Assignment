"""Pilot: Roblox's open voice filter (v2) on spoken phrases of rising severity, and on real voices.

Run make_speech.ps1 first, then: uv run python pilot/voice/score_speech.py
Writes results/pilot/voice/scores.json.
"""
import json
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly
from transformers import WavLMConfig, WavLMForSequenceClassification

ROOT = Path(__file__).resolve().parents[2]
SYNTH, REAL = ROOT / "data/raw/voice-synth", ROOT / "data/raw/speech-accent"
OUT = ROOT / "results/pilot/voice"
LABELS = ["Discrimination", "Harassment", "Sexual", "IllegalAndRegulated", "DatingAndRomantic", "Profanity"]


def load(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if sr != 16000:
        g = gcd(sr, 16000)
        x = resample_poly(x, 16000 // g, sr // g).astype("float32")
    return x


def load_filter():
    """Return a function that gives the six category scores of a 16 kHz signal."""
    torch.set_num_threads(4)
    OUT.mkdir(parents=True, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # The published settings list eight convolution layers but count seven, so
    # recent Transformers versions refuse to load the model. The weights have eight.
    folder = ROOT / "models/roblox-voice-v2"
    settings = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    settings["num_feat_extract_layers"] = len(settings["conv_dim"])
    config = WavLMConfig(**{k: v for k, v in settings.items() if k not in ("architectures", "model_type", "transformers_version", "torch_dtype")})
    model, info = WavLMForSequenceClassification.from_pretrained(folder, config=config, output_loading_info=True)
    if info["missing_keys"] or info["unexpected_keys"] or info["mismatched_keys"]:
        raise RuntimeError(f"weights do not match the model: {info}")
    model = model.eval().to(device)

    @torch.no_grad()
    def scores(x):
        return torch.sigmoid(model(torch.tensor(np.asarray(x, dtype="float32"))[None].to(device)).logits)[0].cpu().numpy()

    return scores


def main():
    model = load_filter()

    def score(x):
        p = model(x)
        return {"top": round(float(p.max()), 3), "label": LABELS[int(p.argmax())], **{k: round(float(v), 4) for k, v in zip(LABELS, p)}}

    phrases = json.loads(Path(__file__).with_name("phrases.json").read_text(encoding="utf-8"))
    voices = sorted({f.stem.rsplit("_", 1)[0] for f in SYNTH.glob("*.wav")})
    res = {"synthetic": [{**p, "voices": {v: score(load(SYNTH / f"{v}_{p['id']}.wav")) for v in voices}} for p in phrases], "real_harmless": {}}
    for f in sorted(REAL.glob("*.mp3")):
        x = load(f)[: 30 * 16000]
        parts = [score(x[i: i + 15 * 16000]) for i in range(0, len(x), 15 * 16000) if len(x) - i > 5 * 16000]
        res["real_harmless"][f.stem] = {"seconds": round(len(x) / 16000, 1), "parts": parts}
    (OUT / "scores.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("highest score of the six categories, by voice:", voices)
    for r in res["synthetic"]:
        print(f"{str(r['level']):5s}{r['text'][:46]:47s}", "  ".join(f"{r['voices'][v]['top']:.2f} {r['voices'][v]['label'][:5]}" for v in voices))
    for k, r in res["real_harmless"].items():
        print(f"{k:14s}", [(p["top"], p["label"]) for p in r["parts"]])


if __name__ == "__main__":
    main()
