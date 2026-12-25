"""Tests for the stand-in model that lets the lessons run, and be tested, with no real model."""

import pytest

from course_support.stand_in import TRIAGE_REPLIES, StandInModel
from course_support.triage import GOLDEN_SET, PROMPTS


def test_it_replays_the_replies_in_order_and_records_the_prompts():
    model = StandInModel(["one", "two"])
    assert [model("a"), model("b")] == ["one", "two"]
    assert model.prompts == ["a", "b"]


def test_it_refuses_to_invent_a_reply_it_was_not_given():
    model = StandInModel(["one"])
    model("a")
    with pytest.raises(AssertionError, match="has 1 replies but was called 2 times"):
        model("b")


def test_there_is_one_triage_reply_per_golden_message_for_each_prompt():
    assert set(TRIAGE_REPLIES) == set(PROMPTS)
    for replies in TRIAGE_REPLIES.values():
        assert len(replies) == len(GOLDEN_SET)
