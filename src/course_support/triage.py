"""Harbour View Hotel's guest messages, sorted into four labels: the task that lesson 1 measures two prompts on.

Every message is invented. Harbour View Hotel, its guests and their messages describe no real hotel or person.

A **golden set** is a list of cases whose right answers a person has checked and trusts. `GOLDEN_SET` holds 12 guest
messages, three for each label, with the label a person gave each one. `EXAMPLES` holds four more, one per label, for
the few-shot prompt. They are kept apart from the golden set: a prompt that shows the model the very messages it is
then scored on measures nothing.
"""

# The four labels that every guest message gets, in a fixed order.
LABELS = ("booking", "complaint", "question", "praise")

# The golden set: (message, the label a person gave it). Three messages per label.
GOLDEN_SET = [
    ("Could I add a second night to my stay, arriving on the 14th?", "booking"),
    ("The shower in our room has been cold every morning since we arrived.", "complaint"),
    ("Is breakfast included in the price, or do we pay for it separately?", "question"),
    ("Thank you for the flowers in our room. It made our anniversary.", "praise"),
    ("We would like to book a table for four in the restaurant on Saturday at seven.", "booking"),
    ("Nobody answered the phone at reception for twenty minutes last night.", "complaint"),
    ("What time does the swimming pool open on Sundays?", "question"),
    ("The staff at the front desk were wonderful when my flight was delayed.", "praise"),
    ("Please reserve a sea-view room for two adults from 3 to 6 June.", "booking"),
    ("Our room was not cleaned today, and the bin is overflowing.", "complaint"),
    ("Do you allow dogs in the rooms?", "question"),
    ("Best fish supper we have had in years. Please thank the chef.", "praise"),
]

# The few-shot prompt's examples: one per label, none of them in the golden set.
EXAMPLES = [
    ("Can I move my booking from Friday to Saturday?", "booking"),
    ("The lift has been out of order for two days.", "complaint"),
    ("Is there parking at the hotel?", "question"),
    ("The view from our balcony was beautiful.", "praise"),
]

INSTRUCTION = (
    "Sort this message from a hotel guest into one of these labels: booking, complaint, question, praise. "
    "Reply with the label only."
)


def zero_shot_prompt(message: str) -> str:
    """The zero-shot prompt: the instruction and the message, with no examples."""
    return f"{INSTRUCTION}\n\nMessage: {message}\nLabel:"


def few_shot_prompt(message: str) -> str:
    """The few-shot prompt: the instruction, one worked example per label, then the message."""
    shown = "\n\n".join(f"Message: {text}\nLabel: {label}" for text, label in EXAMPLES)
    return f"{INSTRUCTION}\n\n{shown}\n\nMessage: {message}\nLabel:"


# The two prompts that lesson 1 compares, by name.
PROMPTS = {"zero-shot": zero_shot_prompt, "few-shot": few_shot_prompt}
