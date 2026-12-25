"""A stand-in for a language model, for tests and for running a lesson without one.

A real model needs a running server, and its replies can change from run to run. A test needs the opposite: the same
reply every time, with no network. `StandInModel(replies)` is a function that takes a prompt and returns the next of
`replies`, in order, and keeps every prompt it was sent in `prompts`.

The reply lists below are **hand-written**. They are not a recording of any model. They are written in the shape that a
small model's replies take, with the faults that its replies really have (a sentence where a single word was asked
for, a wrong label, a hedge between two answers), so that a lesson's checks have something to catch. A number that a
lesson measures on them shows how the measurement works; it says nothing about how well any real model or prompt does.
Every message and detail in them is invented.
"""

from dataclasses import dataclass, field


@dataclass
class StandInModel:
    """A pretend model: each call returns the next reply, in order, and records the prompt it was given."""

    replies: list[str]
    prompts: list[str] = field(default_factory=list)

    def __call__(self, prompt: str) -> str:
        if len(self.prompts) >= len(self.replies):
            raise AssertionError(
                f"The stand-in model has {len(self.replies)} replies but was called {len(self.prompts) + 1} times."
            )
        self.prompts.append(prompt)
        return self.replies[len(self.prompts) - 1]


# Lesson 1: hand-written replies to each prompt, one per message of `course_support.triage.GOLDEN_SET`, in its order.
TRIAGE_REPLIES = {
    "zero-shot": [
        "Booking",  # right
        "This message is a complaint.",  # a sentence, not the label alone
        "question",  # right
        "Praise!",  # right
        "Label: booking",  # repeats the prompt's "Label:"
        "complaint",  # right
        "Question.",  # right
        "complaint",  # wrong: the guest is praising the staff, and the delayed flight misleads
        "booking",  # right
        "I would sort this as a complaint, because the room was not cleaned.",  # a sentence
        "booking",  # wrong: a question about dogs
        "Praise or question",  # a hedge between two labels
    ],
    "few-shot": [
        "booking",
        "complaint",
        "question",
        "praise",
        "booking",
        "complaint",
        "question",
        "praise",
        "booking",
        "complaint.",
        "booking",  # wrong: a question about dogs
        "praise",
    ],
}
