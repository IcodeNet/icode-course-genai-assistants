"""Tests for the invented guest messages and the two prompts that lesson 1 measures."""

from collections import Counter

from course_support.triage import EXAMPLES, GOLDEN_SET, INSTRUCTION, LABELS, few_shot_prompt, zero_shot_prompt


def test_the_golden_set_has_three_messages_per_label():
    assert Counter(label for _, label in GOLDEN_SET) == dict.fromkeys(LABELS, 3)


def test_the_examples_cover_every_label_and_none_is_in_the_golden_set():
    assert sorted(label for _, label in EXAMPLES) == sorted(LABELS)
    assert not {text for text, _ in EXAMPLES} & {text for text, _ in GOLDEN_SET}


def test_both_prompts_carry_the_instruction_and_end_with_the_message():
    for prompt in (zero_shot_prompt("Hello"), few_shot_prompt("Hello")):
        assert prompt.startswith(INSTRUCTION)
        assert prompt.endswith("Message: Hello\nLabel:")


def test_only_the_few_shot_prompt_shows_examples():
    assert EXAMPLES[0][0] not in zero_shot_prompt("Hello")
    assert all(text in few_shot_prompt("Hello") for text, _ in EXAMPLES)
