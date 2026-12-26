"""Tests for step 1.3. They use invented guests, hand-written drafts and scripted decisions only, and need no model."""

import copy

import pytest

from course_support.front_desk import GUESTS, MESSAGES
from course_support.stand_in import GUEST_REPLY_DRAFTS, StandInModel
from main import (
    FIRST_PREV,
    SCRIPTED_DECISIONS,
    add_entry,
    apply_decision,
    entry_hash,
    pre_send_checks,
    run_queue,
    scripted_clock,
    verify_log,
)

GOOD = (
    "Dear Nadia, thank you for your message. We can offer you a late check-out until 1 pm on Sunday at no extra "
    "charge. Kind regards, the front desk team."
)


def test_a_good_reply_passes_every_check():
    assert pre_send_checks(GOOD, "G1", GUESTS) == []


def test_length_limits():
    assert pre_send_checks("Dear Nadia, yes.", "G1", GUESTS) == ["too short"]
    assert pre_send_checks("Dear Nadia, " + "thank you " * 70, "G1", GUESTS) == ["too long"]


def test_the_guest_is_greeted_by_name():
    assert pre_send_checks(GOOD.replace("Nadia", "guest"), "G1", GUESTS) == ["does not use the guest's first name"]


def test_another_guest_is_found_by_first_name_or_surname_and_reported_by_id():
    assert pre_send_checks(GOOD + " Tomasz says hello.", "G1", GUESTS) == ["names another guest (G2)"]
    assert pre_send_checks(GOOD + " Ms Marwood agrees.", "G1", GUESTS) == ["names another guest (G5)"]


def test_a_name_inside_another_word_is_not_a_name():
    assert pre_send_checks(GOOD + " Our Pinesmarwoodland walk is open.", "G1", GUESTS) == []


def test_another_room_number_is_found_and_the_guests_own_is_not():
    assert pre_send_checks(GOOD + " Room 118 is quiet.", "G1", GUESTS) == ["gives another room number (118)"]
    assert pre_send_checks(GOOD + " Room 214 is ready.", "G1", GUESTS) == []


def test_contact_details():
    assert pre_send_checks(GOOD + " Write to nadia.pembrook@example.com.", "G1", GUESTS) == []
    assert pre_send_checks(GOOD + " Write to desk@example.com.", "G1", GUESTS) == [
        "has an email address that is not the guest's"
    ]
    assert pre_send_checks(GOOD + " Call 07700 900123.", "G1", GUESTS) == ["has a phone number"]


def test_tone():
    assert pre_send_checks(GOOD + " As I said, calm down.", "G1", GUESTS) == ["blunt: as i said", "blunt: calm down"]
    assert pre_send_checks(GOOD + " It is NOT possible.", "G1", GUESTS) == ["shouts"]
    assert pre_send_checks(GOOD + " Free WiFi in the bar.", "G1", GUESTS) == []


def test_approve_sends_a_draft_that_passes():
    assert apply_decision(GOOD, {"by": "Duty manager", "action": "approve"}, "G1", GUESTS) == {
        "status": "sent",
        "text": GOOD,
        "problems": [],
    }


def test_a_person_cannot_approve_past_a_check():
    outcome = apply_decision(GOOD + " Call 07700 900123.", {"by": "Receptionist", "action": "approve"}, "G1", GUESTS)
    assert outcome == {"status": "blocked", "text": None, "problems": ["has a phone number"]}


def test_edit_sends_the_edited_text_and_checks_it_too():
    fixed = {"by": "Duty manager", "action": "edit", "text": GOOD}
    assert apply_decision("Rude draft.", fixed, "G1", GUESTS)["text"] == GOOD
    worse = {"by": "Duty manager", "action": "edit", "text": "Dear Nadia, calm down."}
    assert apply_decision(GOOD, worse, "G1", GUESTS)["status"] == "blocked"


def test_reject_needs_a_reason():
    decision = {"by": "Duty manager", "action": "reject", "reason": "Needs the manager."}
    assert apply_decision(GOOD, decision, "G1", GUESTS) == {"status": "rejected", "text": None, "problems": []}
    with pytest.raises(ValueError, match="A rejection needs a reason"):
        apply_decision(GOOD, {"by": "Duty manager", "action": "reject", "reason": "  "}, "G1", GUESTS)


def test_every_decision_names_a_person_and_a_known_action():
    with pytest.raises(ValueError, match="A decision needs the name of the person who made it"):
        apply_decision(GOOD, {"action": "approve"}, "G1", GUESTS)
    with pytest.raises(ValueError, match="Unknown action: send"):
        apply_decision(GOOD, {"by": "Duty manager", "action": "send"}, "G1", GUESTS)


def test_the_log_numbers_and_chains_its_entries():
    log = []
    first = add_entry(log, {"action": "drafted"})
    second = add_entry(log, {"action": "approve"})
    assert (first["seq"], first["prev"]) == (1, FIRST_PREV)
    assert (second["seq"], second["prev"]) == (2, first["hash"])
    assert second["hash"] == entry_hash(second)
    assert log == [first, second]


def test_a_log_that_is_untouched_checks_out():
    log = []
    for action in ("drafted", "approve", "drafted"):
        add_entry(log, {"action": action})
    assert verify_log(log) is None
    assert verify_log([]) is None


def test_a_changed_removed_or_reordered_entry_shows():
    log = []
    for action in ("drafted", "approve", "drafted", "reject"):
        add_entry(log, {"action": action})
    changed = copy.deepcopy(log)
    changed[1]["action"] = "reject"
    assert verify_log(changed) == 2
    assert verify_log(log[:1] + log[2:]) == 3
    assert verify_log([log[1], log[0]] + log[2:]) == 2


def test_the_scripted_queue():
    outbox, waiting, log = run_queue(
        MESSAGES, StandInModel(GUEST_REPLY_DRAFTS), lambda m, t, p: SCRIPTED_DECISIONS[m["id"]], scripted_clock()
    )
    assert [mail["message"] for mail in outbox] == ["M1", "M2", "M6"]
    assert [message["id"] for message in waiting] == ["M3"]
    assert len(log) == 2 * len(MESSAGES)
    assert verify_log(log) is None
    names = {part for guest in GUESTS.values() for part in guest["name"].split()}
    assert all(name not in str(entry) for entry in log for name in names)


def test_the_first_name_must_be_a_whole_word():
    draft = "Dear guest, thanks for your note about the business lounge; we have shared our guidelines with the team."
    assert "does not use the guest's first name" in pre_send_checks(draft, "G5", GUESTS)


def test_entries_cut_off_the_end_are_not_seen():
    # A known limit: a log with its last entry removed is still a valid chain, so it must be checked elsewhere.
    outbox, waiting, log = run_queue(
        MESSAGES, StandInModel(GUEST_REPLY_DRAFTS), lambda m, t, p: SCRIPTED_DECISIONS[m["id"]], scripted_clock()
    )
    assert verify_log(log[:-1]) is None
