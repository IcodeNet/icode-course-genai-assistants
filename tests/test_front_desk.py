"""Tests for the invented front desk: its guests, their messages and step 1.3's hand-written drafts."""

import re

from course_support.front_desk import GUESTS, MESSAGES
from course_support.stand_in import GUEST_REPLY_DRAFTS


def test_every_email_address_is_at_the_reserved_example_domain():
    for guest in GUESTS.values():
        assert guest["email"].endswith("@example.com")
    for draft in GUEST_REPLY_DRAFTS:
        for address in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", draft):
            assert address.endswith("@example.com")


def test_every_message_comes_from_a_known_guest_and_has_its_own_id():
    assert all(message["guest"] in GUESTS for message in MESSAGES)
    assert len({message["id"] for message in MESSAGES}) == len(MESSAGES)


def test_there_is_one_draft_per_message():
    assert len(GUEST_REPLY_DRAFTS) == len(MESSAGES)


def test_rooms_and_first_names_are_each_guests_own():
    assert len({guest["room"] for guest in GUESTS.values()}) == len(GUESTS)
    assert all(guest["name"].startswith(guest["first"] + " ") for guest in GUESTS.values())
