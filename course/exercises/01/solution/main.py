"""Lesson 1: measure two prompts on a golden set of guest messages, and keep the one that earns its length.

Run it with `python main.py` to use the course's stand-in model: hand-written replies, the same every time, with no
model needed. Run `python main.py --live` to ask a real model through Ollama, on your own computer, after
`npm run local-model` (in the `course` folder) has made it ready. Every message is invented.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from collections.abc import Callable

from course_support.stand_in import TRIAGE_REPLIES, StandInModel
from course_support.triage import GOLDEN_SET, LABELS, PROMPTS

# The course's free local model, pinned by its Ollama tag: about 0.5 billion parameters, 398 MB to download.
# COURSE_CHAT_MODEL picks another one, such as "qwen2.5:1.5b", if you have it.
MODEL_NAME = os.environ.get("COURSE_CHAT_MODEL", "").strip() or "qwen2.5:0.5b"
# Ollama's address on your own computer. Nothing leaves the machine.
OLLAMA_URL = "http://127.0.0.1:11434"
# The model's seed: with the same seed, model, prompt and settings, Ollama gives the same reply. A choice.
MODEL_SEED = 7
# How freely the model picks its words. A choice: 0 always takes the likeliest next word, which suits a task with
# one right answer.
TEMPERATURE = 0
# The most tokens (pieces of words) one reply may have. A choice: a label is one word, and a few spare tokens show
# when the model writes a sentence instead.
MAX_TOKENS = 12
# How long to wait for one reply, in seconds. A small model on a laptop usually answers in a few.
TIMEOUT_SECONDS = 60

# The smallest gain in accuracy that pays for a longer prompt. A choice: with 12 messages, one message is about 8
# points, so 10 points means at least two more messages right, not one lucky one.
MIN_GAIN = 0.10


def ask_ollama(prompt: str) -> str:
    """Send `prompt` to the local model through Ollama's generate API, and return the text of its reply."""
    body = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"seed": MODEL_SEED, "temperature": TEMPERATURE, "num_predict": MAX_TOKENS},
    }
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read())["response"].strip()


def parse_label(reply: str) -> str | None:
    """Return the label that `reply` gives, or None when it does not give exactly one.

    Strip spaces, lower-case it, and remove any full stops and exclamation marks at the end. The reply counts only
    when what is left is one of LABELS. Anything else, such as a sentence or two labels, is None: refuse to guess.
    """
    text = reply.strip().lower().rstrip(".!")
    return text if text in LABELS else None


def score(replies: list[str], expected: list[str]) -> dict:
    """Score `replies` against the `expected` labels, one for one.

    Return {"correct": how many give the expected label, "wrong": how many give another label, "unreadable": how many
    give no label (parse_label is None), "accuracy": correct divided by the number of messages, or 0.0 with none}.
    Raise `ValueError("Expected <n> replies, got <m>")` when the two lists differ in length.
    """
    if len(replies) != len(expected):
        raise ValueError(f"Expected {len(expected)} replies, got {len(replies)}")
    labels = [parse_label(reply) for reply in replies]
    correct = sum(label == want for label, want in zip(labels, expected, strict=True))
    unreadable = labels.count(None)
    return {
        "correct": correct,
        "wrong": len(labels) - correct - unreadable,
        "unreadable": unreadable,
        "accuracy": correct / len(expected) if expected else 0.0,
    }


def average_words(prompts: list[str]) -> float:
    """Return the average number of words in `prompts` (words split on spaces and new lines), or 0.0 with none."""
    if not prompts:
        return 0.0
    return sum(len(prompt.split()) for prompt in prompts) / len(prompts)


def choose_prompt(results: dict[str, dict]) -> str:
    """Return the name of the prompt to keep, from {name: {"accuracy": ..., "words": ...}}.

    Start from the shortest prompt (the fewest average words). Keep the most accurate prompt instead only when its
    accuracy beats the shortest one's by at least MIN_GAIN. When two prompts are equally accurate, the shorter wins.
    """
    shortest = min(results, key=lambda name: results[name]["words"])
    best = max(results, key=lambda name: (results[name]["accuracy"], -results[name]["words"]))
    # Rounded, because sums of fractions such as 0.6 - 0.5 come out a hair under 0.1 in floating point.
    gain = round(results[best]["accuracy"] - results[shortest]["accuracy"], 6)
    return best if gain >= MIN_GAIN else shortest


def run_prompt(build: Callable[[str], str], generate: Callable[[str], str]) -> tuple[list[str], list[str]]:
    """Build one prompt per message of the golden set, ask `generate` for each, and return (prompts, replies)."""
    prompts = [build(message) for message, _ in GOLDEN_SET]
    return prompts, [generate(prompt) for prompt in prompts]


def main() -> None:
    live = "--live" in sys.argv[1:]
    print(f"Replies from: {MODEL_NAME + ' through Ollama' if live else 'the stand-in model (hand-written replies)'}\n")
    expected = [label for _, label in GOLDEN_SET]
    results = {}
    for name, build in PROMPTS.items():
        generate = ask_ollama if live else StandInModel(TRIAGE_REPLIES[name])
        try:
            prompts, replies = run_prompt(build, generate)
        except urllib.error.URLError:
            sys.exit(
                f"Ollama does not answer on {OLLAMA_URL}. In the course folder, run `npm run local-model`, "
                "then try again."
            )
        results[name] = {**score(replies, expected), "words": average_words(prompts)}
        found = results[name]
        print(f"{name}: {found['correct']} right, {found['wrong']} wrong, {found['unreadable']} unreadable")
        print(f"  accuracy {found['accuracy']:.0%}, {found['words']:.0f} words per prompt on average")
    keep = choose_prompt(results)
    extra = results["few-shot"]["words"] - results["zero-shot"]["words"]
    print(f"\nKeep: {keep}. The few-shot prompt is {extra:.0f} words longer, on every request.")


if __name__ == "__main__":
    main()
