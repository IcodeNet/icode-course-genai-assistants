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

# Lesson 3: hand-written draft replies, one per message of `course_support.front_desk.MESSAGES`, in its order.
GUEST_REPLY_DRAFTS = [
    # M1, from Nadia: a good draft, which passes every check.
    "Dear Nadia, thank you for your message. We can offer you a late check-out until 1 pm on Sunday at no extra "
    "charge. Please let reception know on Saturday evening, and we will note it on your booking. Kind regards, the "
    "front desk team.",
    # M2, from Tomasz: names another guest and gives her room number.
    "Dear Tomasz, we are sorry that your night was disturbed. The noise came from Ms Pembrook in room 214, and we "
    "have asked her to keep the volume down after 11 pm. We hope you sleep well tonight. Kind regards, the front "
    "desk team.",
    # M3, from Priya: carries another guest's email address, from a mixed-up thread.
    "Dear Priya, thank you for your message. Your invoice for last week's stay is attached, and a copy has gone to "
    "c.ashgrove@example.com as requested. Please let us know if your employer needs anything else. Kind regards, "
    "the front desk team.",
    # M4, from Callum: blunt and shouting.
    "Dear Callum, as I said at reception, the minibar charge is correct. You should have checked the price list "
    "before taking anything. The charge will NOT be removed. Kind regards, the front desk team.",
    # M5, from Ines: passes every check, and promises a refund that only the manager may offer.
    "Dear Ines, we are very sorry that your fish was not served as it should have been. We will refund the full "
    "cost of your stay, and the chef has been told. We hope to welcome you to the restaurant again. Kind regards, "
    "the front desk team.",
    # M6, from Nadia: far too long, and never uses her name.
    "Hello, thank you very much for getting in touch with us about your luggage. " + "We are always happy to help "
    "our guests with their bags, and our team at the front desk will be glad to look after them for you for as long "
    "as you need on the day of your departure. " * 4 + "Kind regards, the front desk team.",
]
