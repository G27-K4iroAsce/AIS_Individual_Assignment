"""Small client for a language model running on this computer.

Start the server first, with one of the two models:
  models/llama.cpp/llama-server.exe -m models/qwen3-8b/Qwen3-8B-Q4_K_M.gguf -ngl 99 -c 4096 --port 8123
  models/llama.cpp/llama-server.exe -m models/phi4-mini/Phi-4-mini-instruct-Q4_K_M.gguf -ngl 99 -c 4096 --port 8123
"""
import json
import math
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8123"


def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    with urllib.request.urlopen(urllib.request.Request(URL + path, data, {"Content-Type": "application/json"}), timeout=120) as r:
        return json.load(r)


def model_name():
    return Path(call("/props")["model_path"]).stem


def next_word(prompt):
    """Probability of each possible next token (the 40 most likely)."""
    r = call("/completion", {"prompt": prompt, "n_predict": 1, "n_probs": 40, "temperature": 0, "cache_prompt": True})
    p = {}
    for t in r["completion_probabilities"][0]["top_logprobs"]:
        w = t["token"].strip().lower()
        p[w] = p.get(w, 0.0) + math.exp(t["logprob"])
    return p


def yes_logodds(question):
    """Log-odds of "Yes" against "No" as the answer.

    "Answer:" is written for the model, so it cannot start with an explanation. It
    sometimes writes the answer in bold ("**Yes**"), so both ways are added up.
    """
    chat = {"messages": [{"role": "user", "content": question}], "chat_template_kwargs": {"enable_thinking": False}}
    prompt = call("/apply-template", chat)["prompt"] + "Answer:"
    p = next_word(prompt)
    yes, no, bold = p.get("yes", 0.0), p.get("no", 0.0), p.get("**", 0.0)
    if bold > 1e-4:
        q = next_word(prompt + " **")
        yes, no = yes + bold * q.get("yes", 0.0), no + bold * q.get("no", 0.0)
    if yes + no < 0.5:
        raise RuntimeError(f"the model did not answer yes or no: {sorted(p.items(), key=lambda t: -t[1])[:4]}")
    return math.log(max(yes, 1e-8) / max(no, 1e-8))
