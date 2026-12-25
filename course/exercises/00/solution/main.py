"""Start here: the needs an invented hotel has, and the part of this course that answers each one.

Run it with `python main.py`. Everything in it is invented.
"""

# The three parts of this course. Each one is named by what the need asks for.
KINDS = {
    "a model that does one task reliably": "prompting and fine-tuning",
    "new text, pictures or video": "content generation",
    "a conversation with a guest, typed or spoken": "assistants",
}

# Needs that the invented Harbour View Hotel has, each with what it asks for.
NEEDS = {
    "Sort guest messages into booking, complaint, question and praise": "a model that does one task reliably",
    "Write every reply in the hotel's own house style": "a model that does one task reliably",
    "Draft replies to guests' emails for the front desk to approve": "new text, pictures or video",
    "A picture for the spring offer, labelled as made by AI": "new text, pictures or video",
    "Answer guests' questions in a chat, and pass hard ones to staff": "a conversation with a guest, typed or spoken",
    "A voice assistant at reception that works without the internet": "a conversation with a guest, typed or spoken",
}


def kind_for(asks_for: str) -> str:
    """Return the part of the course, from KINDS, for a need that asks for `asks_for`.

    Raise `ValueError("Unknown need: <asks_for>")` when `asks_for` is not one of the keys of KINDS.
    """
    if asks_for not in KINDS:
        raise ValueError(f"Unknown need: {asks_for}")
    return KINDS[asks_for]


def plan(needs: dict[str, str]) -> dict[str, list[str]]:
    """Group the needs by part of the course: {part: [needs, in the order given]}.

    Every part in KINDS is a key, in the order of KINDS, even when no need asks for it.
    """
    grouped: dict[str, list[str]] = {kind: [] for kind in KINDS.values()}
    for need, asks_for in needs.items():
        grouped[kind_for(asks_for)].append(need)
    return grouped


def main() -> None:
    for kind, needs in plan(NEEDS).items():
        print(f"{kind}:")
        for need in needs:
            print(f"  {need}")


if __name__ == "__main__":
    main()
