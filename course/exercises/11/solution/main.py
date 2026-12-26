"""Lesson 2: prompt or fine-tune? Count what LoRA trains, watch it learn on the CPU, and work out when it pays.

Run it with `python main.py`. It needs no model and no download: the LoRA demonstration trains a small add-on to one
invented layer of numbers, with numpy, in under a second. Every need and number in it is invented or measured here.
"""

import math

import numpy as np

from course_support.triage import GOLDEN_SET, few_shot_prompt, zero_shot_prompt

# --- The LoRA demonstration -------------------------------------------------------------------------------------------
# The seed of the demonstration's random numbers: the same seed gives the same layer, task and result everywhere.
DEMO_SEED = 2026
# The size of the invented layer: it takes 32 numbers in and gives 32 out. A choice: small enough to train in a moment.
DEMO_SIZE = 32
# The rank of the change that the invented task needs from the layer. A choice: low on purpose, as LoRA assumes.
TASK_RANK = 2
# How many invented inputs the add-on learns from. A choice.
DEMO_SAMPLES = 256
# How many steps of training, and how big each step is. Choices that let every rank below settle.
TRAINING_STEPS = 2000
LEARNING_RATE = 0.5
# The ranks of add-on to try: one too small for the task, one just right, one with room to spare.
RANKS_TO_TRY = (1, 2, 4)

# --- Counting what LoRA trains ----------------------------------------------------------------------------------------
# An example layer shape, for counting: 1,024 numbers in and 1,024 out. A choice, not any particular model's layer.
EXAMPLE_LAYER = (1024, 1024)
# The ranks to count for it. Choices: small ranks are the usual starting point.
RANKS_TO_COUNT = (4, 8, 16)

# --- When fine-tuning pays --------------------------------------------------------------------------------------------
# A training word costs about three times a word that the model only reads: training runs the model forwards and then
# backwards, about 6 operations per parameter for each token against 2 for reading one (Kaplan and others, 2020). An
# approximation, used for both prompts and training, so that the two costs are in the same unit.
TRAINING_COST_FACTOR = 3
# How many times training goes through the examples. A choice: a few passes are usual for a small set.
EPOCHS = 3
# The fewest labelled examples this course would fine-tune on. A choice of this course, not a provider's rule: fewer
# examples than this rarely teach a model more than a good prompt does.
MIN_EXAMPLES = 200


def lora_parameters(d_in: int, d_out: int, rank: int) -> int:
    """Return how many numbers a LoRA add-on of `rank` trains for a layer with `d_in` inputs and `d_out` outputs.

    The add-on is two small matrices: A with `rank` rows and `d_in` columns, and B with `d_out` rows and `rank` columns.
    Raise `ValueError("rank must be at least 1")` when `rank` is below 1.
    """
    if rank < 1:
        raise ValueError("rank must be at least 1")
    return rank * (d_in + d_out)


def adapter_output(x: np.ndarray, weight: np.ndarray, a: np.ndarray, b: np.ndarray, alpha: float) -> np.ndarray:
    """Return the layer's output for inputs `x` (one input per row) with a LoRA add-on.

    The frozen layer gives `x @ weight.T`. The add-on gives `x @ a.T @ b.T`, scaled by `alpha / rank`, where `rank` is
    the number of rows of `a`. Return the sum of the two.
    """
    rank = a.shape[0]
    return x @ weight.T + (alpha / rank) * (x @ a.T @ b.T)


def break_even_requests(extra_prompt_words: float, examples: int, words_per_example: float) -> int | None:
    """Return how many requests it takes for fine-tuning to cost less than a longer prompt, or None if it never does.

    Training reads `examples` x `words_per_example` words, EPOCHS times, and each training word costs
    TRAINING_COST_FACTOR words of reading. A fine-tuned model saves `extra_prompt_words` on every request. Return the
    training cost divided by the saving, rounded up. With no saving (`extra_prompt_words` of 0 or less), return None.
    """
    if extra_prompt_words <= 0:
        return None
    training_cost = examples * words_per_example * EPOCHS * TRAINING_COST_FACTOR
    return math.ceil(training_cost / extra_prompt_words)


def choose_approach(need: dict) -> tuple[str, str]:
    """Return (approach, reason) for one need, by the first of these rules that applies:

    1. "facts_change" is true: ("prompt with the facts", "the facts change, and a fine-tuned model would keep old
       ones");
    2. "prompt_meets_target" is true: ("prompt", "a prompt already meets the target");
    3. "labelled_examples" is below MIN_EXAMPLES: ("prompt", "too few examples to fine-tune: collect at least
       <MIN_EXAMPLES>");
    4. break_even_requests(...) is None or above "requests": ("prompt", "fine-tuning would not pay back within
       <requests> requests");
    5. otherwise: ("fine-tune", "pays back after <break-even> of <requests> requests").

    Rule 4 calls break_even_requests with the need's "extra_prompt_words", "labelled_examples" and
    "words_per_example".
    """
    if need["facts_change"]:
        return "prompt with the facts", "the facts change, and a fine-tuned model would keep old ones"
    if need["prompt_meets_target"]:
        return "prompt", "a prompt already meets the target"
    if need["labelled_examples"] < MIN_EXAMPLES:
        return "prompt", f"too few examples to fine-tune: collect at least {MIN_EXAMPLES}"
    even = break_even_requests(need["extra_prompt_words"], need["labelled_examples"], need["words_per_example"])
    if even is None or even > need["requests"]:
        return "prompt", f"fine-tuning would not pay back within {need['requests']} requests"
    return "fine-tune", f"pays back after {even} of {need['requests']} requests"


def demo_task(seed: int = DEMO_SEED) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Invent a frozen layer, inputs, and the outputs that the task wants: the layer plus a change of rank TASK_RANK."""
    rng = np.random.default_rng(seed)
    weight = rng.normal(size=(DEMO_SIZE, DEMO_SIZE)) / math.sqrt(DEMO_SIZE)
    change = rng.normal(size=(DEMO_SIZE, TASK_RANK)) @ rng.normal(size=(TASK_RANK, DEMO_SIZE)) / DEMO_SIZE
    x = rng.normal(size=(DEMO_SAMPLES, DEMO_SIZE))
    return weight, x, x @ (weight + change).T


def error(predicted: np.ndarray, wanted: np.ndarray) -> float:
    """The mean squared error: the average of the squared differences, 0 when every output is exactly right."""
    return float(np.mean((predicted - wanted) ** 2))


def fit_adapter(weight: np.ndarray, x: np.ndarray, y: np.ndarray, rank: int, seed: int = DEMO_SEED) -> dict:
    """Train a LoRA add-on of `rank` by gradient descent, with `weight` frozen, and return its errors and size.

    As in the LoRA paper, A starts small and random and B starts at zero, so the add-on changes nothing at first.
    """
    rng = np.random.default_rng(seed)
    a = rng.normal(size=(rank, DEMO_SIZE)) / math.sqrt(DEMO_SIZE)
    b = np.zeros((DEMO_SIZE, rank))
    alpha = rank  # alpha / rank = 1: the add-on's output is not scaled up or down
    before = error(adapter_output(x, weight, a, b, alpha), y)
    for _ in range(TRAINING_STEPS):
        # How the error changes with each output, then with each number of B and A (the chain rule).
        grad_out = 2 * (adapter_output(x, weight, a, b, alpha) - y) / y.size
        grad_b = (alpha / rank) * grad_out.T @ (x @ a.T)
        grad_a = (alpha / rank) * (grad_out @ b).T @ x
        a -= LEARNING_RATE * grad_a
        b -= LEARNING_RATE * grad_b
    return {
        "rank": rank,
        "before": before,
        "after": error(adapter_output(x, weight, a, b, alpha), y),
        "trained": lora_parameters(DEMO_SIZE, DEMO_SIZE, rank),
    }


def average_words(texts: list[str]) -> float:
    """The average number of words in `texts`."""
    return sum(len(text.split()) for text in texts) / len(texts)


def hotel_needs() -> list[dict]:
    """Five invented needs of Harbour View Hotel. The sorting need's numbers are measured from lesson 1's prompts."""
    messages = [message for message, _ in GOLDEN_SET]
    # Measured: the words that the few-shot prompt adds to every request, and the words in one labelled example.
    sorting_extra = average_words([few_shot_prompt(m) for m in messages]) - average_words(
        [zero_shot_prompt(m) for m in messages]
    )
    # An example is counted as message + label only, without the instruction the fine-tuned model still gets at
    # request time. Real training examples usually carry it too, so this makes the break-even earlier still.
    sorting_example = average_words([f"{message} {label}" for message, label in GOLDEN_SET])
    # The house-style needs assume a style guide with example replies of about 400 words in every prompt, and
    # example replies of about 80 words, counted without the guest message each one answers.
    # Assumptions of this example, not measurements.
    style_guide_words, reply_words = 400, 80
    return [
        {
            "name": "Sort guest messages into four labels",
            "facts_change": False,
            "prompt_meets_target": True,  # an assumption: the team measured it with --live and it met its target
            "labelled_examples": 12,
            "requests": 10_950,  # about 30 messages a day for a year, an assumption
            "extra_prompt_words": sorting_extra,
            "words_per_example": sorting_example,
        },
        {
            "name": "Answer questions about this week's spa prices",
            "facts_change": True,
            "prompt_meets_target": False,
            "labelled_examples": 500,
            "requests": 5_000,
            "extra_prompt_words": 150,
            "words_per_example": 40,
        },
        {
            "name": "Write every reply in the house style, starting now",
            "facts_change": False,
            "prompt_meets_target": False,
            "labelled_examples": 60,  # the replies that staff have marked as good so far
            "requests": 10_950,
            "extra_prompt_words": style_guide_words,
            "words_per_example": reply_words,
        },
        {
            "name": "Describe the 40 rooms in the house style, once",
            "facts_change": False,
            "prompt_meets_target": False,
            "labelled_examples": 300,
            "requests": 40,
            "extra_prompt_words": style_guide_words,
            "words_per_example": reply_words,
        },
        {
            "name": "Write every reply in the house style, with 500 approved replies",
            "facts_change": False,
            "prompt_meets_target": False,
            "labelled_examples": 500,
            "requests": 10_950,
            "extra_prompt_words": style_guide_words,
            "words_per_example": reply_words,
        },
    ]


def main() -> None:
    d_in, d_out = EXAMPLE_LAYER
    full = d_in * d_out
    print(f"A layer of {d_in:,} inputs and {d_out:,} outputs has {full:,} numbers. A LoRA add-on trains:")
    for rank in RANKS_TO_COUNT:
        trained = lora_parameters(d_in, d_out, rank)
        print(f"  rank {rank:>2}: {trained:,} numbers, {trained / full:.2%} of the layer")

    weight, x, y = demo_task()
    size = f"{DEMO_SIZE} x {DEMO_SIZE}"
    print(f"\nTraining add-ons on an invented {size} layer whose task needs a change of rank {TASK_RANK}:")
    for rank in RANKS_TO_TRY:
        found = fit_adapter(weight, x, y, rank)
        print(
            f"  rank {rank}: {found['trained']} of {DEMO_SIZE * DEMO_SIZE} numbers trained, "
            f"{found['after'] / found['before']:.1%} of the starting error left"
        )

    needs = hotel_needs()
    sorting = needs[0]
    even = break_even_requests(sorting["extra_prompt_words"], MIN_EXAMPLES, sorting["words_per_example"])
    print(
        f"\nLesson 1's few-shot prompt adds {sorting['extra_prompt_words']:.0f} words to every request. "
        f"Fine-tuning on {MIN_EXAMPLES} examples of {sorting['words_per_example']:.0f} words would pay that back "
        f"after {even:,} requests."
    )

    print("\nPrompt or fine-tune, for five invented needs:")
    for need in needs:
        approach, reason = choose_approach(need)
        print(f"  {need['name']}: {approach} ({reason})")


if __name__ == "__main__":
    main()
