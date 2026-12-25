"""Tests for lesson 1. They use the invented guest messages and hand-written replies only, and need no model."""

import pytest

from course_support.stand_in import StandInModel
from course_support.triage import GOLDEN_SET
from main import average_words, choose_prompt, parse_label, run_prompt, score


def test_a_bare_label_is_read_whatever_its_case_and_end():
    assert parse_label("booking") == "booking"
    assert parse_label("  Complaint.\n") == "complaint"
    assert parse_label("Praise!") == "praise"


def test_anything_but_one_label_is_refused():
    assert parse_label("This message is a complaint.") is None
    assert parse_label("Label: booking") is None
    assert parse_label("Praise or question") is None
    assert parse_label("") is None


def test_score_counts_right_wrong_and_unreadable():
    found = score(["booking", "praise", "I think it is a question"], ["booking", "complaint", "question"])
    assert found == {"correct": 1, "wrong": 1, "unreadable": 1, "accuracy": pytest.approx(1 / 3)}


def test_score_refuses_lists_of_different_lengths():
    with pytest.raises(ValueError, match="Expected 2 replies, got 1"):
        score(["booking"], ["booking", "praise"])


def test_score_of_nothing_is_zero():
    assert score([], []) == {"correct": 0, "wrong": 0, "unreadable": 0, "accuracy": 0.0}


def test_average_words():
    assert average_words(["one two three", "one\ntwo three four five"]) == 4.0
    assert average_words([]) == 0.0


def test_a_longer_prompt_is_kept_only_for_a_real_gain():
    assert choose_prompt({"short": {"accuracy": 0.5, "words": 30}, "long": {"accuracy": 0.9, "words": 80}}) == "long"
    assert choose_prompt({"short": {"accuracy": 0.5, "words": 30}, "long": {"accuracy": 0.55, "words": 80}}) == "short"


def test_a_gain_of_exactly_the_minimum_is_enough():
    assert choose_prompt({"short": {"accuracy": 0.5, "words": 30}, "long": {"accuracy": 0.6, "words": 80}}) == "long"


def test_when_accuracy_ties_the_shorter_prompt_wins():
    assert choose_prompt({"long": {"accuracy": 0.8, "words": 80}, "short": {"accuracy": 0.8, "words": 30}}) == "short"


def test_run_prompt_sends_one_prompt_per_golden_message():
    model = StandInModel(["booking"] * len(GOLDEN_SET))
    prompts, replies = run_prompt(lambda message: f"Label this: {message}", model)
    assert prompts == model.prompts
    assert prompts[0] == f"Label this: {GOLDEN_SET[0][0]}"
    assert replies == ["booking"] * len(GOLDEN_SET)
