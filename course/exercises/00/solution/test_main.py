"""Tests for Start here. They use the invented hotel's needs only."""

import pytest

from main import KINDS, NEEDS, kind_for, plan


def test_one_task_done_reliably_is_prompting_and_fine_tuning():
    assert kind_for("a model that does one task reliably") == "prompting and fine-tuning"


def test_new_text_pictures_or_video_is_content_generation():
    assert kind_for("new text, pictures or video") == "content generation"


def test_a_conversation_with_a_guest_is_an_assistant():
    assert kind_for("a conversation with a guest, typed or spoken") == "assistants"


def test_an_unknown_need_is_an_error():
    with pytest.raises(ValueError, match="Unknown need: a new logo"):
        kind_for("a new logo")


def test_the_plan_groups_the_hotel_needs():
    assert plan(NEEDS) == {
        "prompting and fine-tuning": [
            "Sort guest messages into booking, complaint, question and praise",
            "Write every reply in the hotel's own house style",
        ],
        "content generation": [
            "Draft replies to guests' emails for the front desk to approve",
            "A picture for the spring offer, labelled as made by AI",
        ],
        "assistants": [
            "Answer guests' questions in a chat, and pass hard ones to staff",
            "A voice assistant at reception that works without the internet",
        ],
    }


def test_every_part_is_in_the_plan_even_when_empty():
    assert plan({"A menu card for the restaurant": "new text, pictures or video"}) == {
        "prompting and fine-tuning": [],
        "content generation": ["A menu card for the restaurant"],
        "assistants": [],
    }
    assert list(plan({})) == list(KINDS.values())
