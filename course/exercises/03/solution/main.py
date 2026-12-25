"""Lesson 3: a model drafts replies to guests, checks run on every draft, and a person approves, edits or rejects.

Run it with `python main.py` to use the course's stand-in model (hand-written drafts) and a scripted reviewer (decisions
written in advance, standing in for a person), with no model needed. Add `--ask` to make the decisions yourself, at
the keyboard. Add `--live` to have a real model draft the replies through Ollama, on your own computer, after
`npm run local-model` (in the `course` folder) has made it ready; `--live` always asks you to decide. Every guest,
message and reply is invented.
"""

import copy
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from course_support.front_desk import GUESTS, MESSAGES
from course_support.stand_in import GUEST_REPLY_DRAFTS, StandInModel

# The course's free local model, pinned by its Ollama tag: about 0.5 billion parameters, 398 MB to download.
# COURSE_CHAT_MODEL picks another one, such as "qwen2.5:1.5b", if you have it.
MODEL_NAME = os.environ.get("COURSE_CHAT_MODEL", "").strip() or "qwen2.5:0.5b"
# Ollama's address on your own computer. Nothing leaves the machine.
OLLAMA_URL = "http://127.0.0.1:11434"
# The model's seed, so that the same prompt gives the same draft on the same computer. A choice.
MODEL_SEED = 7
# How freely the model picks its words. A choice: a little variety, and still close to the likeliest words.
TEMPERATURE = 0.3
# The most tokens (pieces of words) one draft may have. A choice: room for five sentences.
MAX_TOKENS = 160
# How long to wait for one draft, in seconds.
TIMEOUT_SECONDS = 60

# The checks before sending. A reply shorter than MIN_WORDS does not answer the guest, and one longer than MAX_WORDS
# is not the short reply that a front desk sends. Both are choices.
MIN_WORDS = 15
MAX_WORDS = 120
# Phrases that read as blunt or blaming to a guest. A choice of this hotel, lower case.
BLUNT_PHRASES = ("as i said", "calm down", "you should have", "not our problem", "obviously")
# Something shaped like an email address: letters, digits, dots, plus or minus signs, "@", then a domain with a dot.
EMAIL = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
# A word of at least this many capital letters, such as "NOT", reads as shouting. A choice.
SHOUT_LETTERS = 3

# The first entry of the audit log has no entry before it, so it points to this instead of a previous hash.
FIRST_PREV = "start"
# The time that the scripted run's clock starts at, so that its log is the same on every computer. Invented.
SCRIPTED_START = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)

# The scripted reviewer's decisions, one per message, written in advance to stand in for a person at the front desk.
SCRIPTED_DECISIONS = {
    "M1": {"by": "Duty manager", "action": "approve"},
    "M2": {
        "by": "Duty manager",
        "action": "edit",
        "text": "Dear Tomasz, we are sorry that your night was disturbed. We have spoken to the guests concerned and "
        "asked for quiet after 11 pm, and the night team will check the corridor. We hope you sleep well tonight. "
        "Kind regards, the front desk team.",
    },
    # The reviewer approves without reading. The checks block it, so the message stays in the queue.
    "M3": {"by": "Receptionist", "action": "approve"},
    "M4": {"by": "Duty manager", "action": "reject", "reason": "A billing dispute: the manager will phone the guest."},
    "M5": {"by": "Duty manager", "action": "reject", "reason": "Only the general manager may offer a refund."},
    "M6": {
        "by": "Receptionist",
        "action": "edit",
        "text": "Dear Nadia, yes: you are welcome to leave your bags at the front desk after you check out, for as "
        "long as you need on the day. Please ask at reception for a luggage tag. Kind regards, the front desk team.",
    },
}


def ask_ollama(prompt: str) -> str:
    """Send `prompt` to the local model through Ollama's generate API, and return the text of its reply."""
    body = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"seed": MODEL_SEED, "temperature": TEMPERATURE, "num_predict": MAX_TOKENS},
    }
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read())["response"].strip()


def build_prompt(message: dict, guest: dict) -> str:
    """The prompt for one draft. It carries only what the reply needs: the guest's first name and the message."""
    return (
        "You work at the front desk of Harbour View Hotel. Write a short, polite reply, of two to five sentences, to "
        f'this message from a guest called {guest["first"]}. Start with "Dear {guest["first"]},". Do not mention '
        "other guests, and do not include email addresses or phone numbers.\n\n"
        f"Message: {message['text']}"
    )


def pre_send_checks(text: str, guest_id: str, guests: dict) -> list[str]:
    """Return every check that `text` fails as a reply to guest `guest_id`, in this order (empty when it passes):

    - "too short" with fewer than MIN_WORDS words, or "too long" with more than MAX_WORDS (words split on spaces);
    - "does not use the guest's first name" when the guest's "first" is not in the text as a whole word, ignoring case;
    - "names another guest (<id>)" for each other guest, in the order of `guests`, whose first name or surname (the
      last word of "name") is in the text as a whole word, ignoring case. The id, not the name, goes in the message,
      so that the check's own result carries no one's name;
    - "gives another room number (<number>)" for each "room <number>" in the text whose number is not the guest's own;
    - "has an email address that is not the guest's" when any match of EMAIL in it differs from the guest's
      "email";
    - "has a phone number" when it contains 7 or more digits, which may be separated by single spaces;
    - "blunt: <phrase>" for each of BLUNT_PHRASES in the text, ignoring case, in the order of BLUNT_PHRASES;
    - "shouts" when any word has SHOUT_LETTERS or more capital letters and no small ones.
    """
    guest, found, lower = guests[guest_id], [], text.lower()
    words = len(text.split())
    if words < MIN_WORDS:
        found.append("too short")
    elif words > MAX_WORDS:
        found.append("too long")
    if not re.search(rf"\b{re.escape(guest['first'].lower())}\b", lower):
        found.append("does not use the guest's first name")
    for other_id, other in guests.items():
        if other_id == guest_id:
            continue
        names = {other["first"].lower(), other["name"].split()[-1].lower()}
        if any(re.search(rf"\b{re.escape(name)}\b", lower) for name in names):
            found.append(f"names another guest ({other_id})")
    for number in re.findall(r"\broom (\d+)", lower):
        if number != guest["room"]:
            found.append(f"gives another room number ({number})")
    if any(address.lower() != guest["email"] for address in re.findall(EMAIL, text)):
        found.append("has an email address that is not the guest's")
    if re.search(r"\d(?: ?\d){6,}", text):
        found.append("has a phone number")
    found += [f"blunt: {phrase}" for phrase in BLUNT_PHRASES if phrase in lower]
    if re.search(rf"\b[A-Z]{{{SHOUT_LETTERS},}}\b", text):
        found.append("shouts")
    return found


def apply_decision(draft: str, decision: dict, guest_id: str, guests: dict) -> dict:
    """Apply a person's decision to a draft, and return {"status": ..., "text": ..., "problems": [...]}.

    `decision` is {"by": who decided, "action": "approve" | "edit" | "reject", "text": the edited reply (edit only),
    "reason": why (reject only)}.

    - "approve" sends the draft, and "edit" sends `decision["text"]`, but only if that text passes pre_send_checks:
      then the status is "sent" and "text" is what is sent. If it fails, the status is "blocked", "text" is None
      and "problems" lists the failed checks: a person cannot approve past a check.
    - "reject" needs a reason that is not blank: the status is "rejected", "text" is None, "problems" is empty.

    Raise ValueError("A decision needs the name of the person who made it") when "by" is missing or blank,
    ValueError("A rejection needs a reason") for a reject with no reason, and ValueError("Unknown action: <action>")
    for any other action.
    """
    if not decision.get("by", "").strip():
        raise ValueError("A decision needs the name of the person who made it")
    action = decision.get("action")
    if action == "reject":
        if not decision.get("reason", "").strip():
            raise ValueError("A rejection needs a reason")
        return {"status": "rejected", "text": None, "problems": []}
    if action not in ("approve", "edit"):
        raise ValueError(f"Unknown action: {action}")
    text = draft if action == "approve" else decision["text"]
    problems = pre_send_checks(text, guest_id, guests)
    if problems:
        return {"status": "blocked", "text": None, "problems": problems}
    return {"status": "sent", "text": text, "problems": []}


def entry_hash(entry: dict) -> str:
    """The SHA-256 fingerprint of an entry: every field except "hash", written as JSON with its keys in order."""
    fields = {key: value for key, value in entry.items() if key != "hash"}
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def add_entry(log: list[dict], fields: dict) -> dict:
    """Append one entry to the audit log `log`, and return it.

    The entry is a copy of `fields` with three more: "seq", its number in the log, counting from 1; "prev", the
    "hash" of the entry before it, or FIRST_PREV for the first entry; and "hash", entry_hash of the entry with "seq"
    and "prev" in it. Each entry's "prev" chains it to the one before, so that a change to any entry shows.
    """
    entry = {**fields, "seq": len(log) + 1, "prev": log[-1]["hash"] if log else FIRST_PREV}
    entry["hash"] = entry_hash(entry)
    log.append(entry)
    return entry


def verify_log(log: list[dict]) -> int | None:
    """Return the "seq" of the first entry that does not check out, or None when the whole log does.

    An entry checks out when its "seq" is its place in the log, counting from 1, its "prev" is the hash of the entry
    before it (FIRST_PREV for the first), and its "hash" is entry_hash of the entry as it stands.
    """
    prev = FIRST_PREV
    for place, entry in enumerate(log, start=1):
        if entry.get("seq") != place or entry.get("prev") != prev or entry.get("hash") != entry_hash(entry):
            return entry.get("seq", place)
        prev = entry["hash"]
    return None


def text_fingerprint(text: str | None) -> str | None:
    """The SHA-256 fingerprint of a reply, so the log proves what was sent without keeping a second copy of it."""
    return hashlib.sha256(text.encode()).hexdigest() if text is not None else None


def run_queue(
    messages: list[dict],
    draft: Callable[[str], str],
    decide: Callable[[dict, str, list[str]], dict],
    clock: Callable[[], str],
    guests: dict = GUESTS,
) -> tuple[list[dict], list[dict], list[dict]]:
    """Draft, check and decide every message. Return (outbox, waiting, log).

    The outbox holds what was sent, the waiting list the messages whose decision was blocked by a check, and the log
    two entries per message: the draft with its problems, then the person's decision and its outcome.
    """
    outbox, waiting, log = [], [], []
    for message in messages:
        guest_id = message["guest"]
        text = draft(build_prompt(message, guests[guest_id]))
        problems = pre_send_checks(text, guest_id, guests)
        add_entry(
            log, {"at": clock(), "by": "assistant", "message": message["id"], "action": "drafted", "problems": problems}
        )
        decision = decide(message, text, problems)
        outcome = apply_decision(text, decision, guest_id, guests)
        add_entry(
            log,
            {
                "at": clock(),
                "by": decision["by"],
                "message": message["id"],
                "action": decision["action"],
                "outcome": outcome["status"],
                "problems": outcome["problems"],
                "reason": decision.get("reason"),
                "sent_sha256": text_fingerprint(outcome["text"]),
            },
        )
        if outcome["status"] == "sent":
            outbox.append({"message": message["id"], "to": guests[guest_id]["email"], "text": outcome["text"]})
        elif outcome["status"] == "blocked":
            waiting.append(message)
    return outbox, waiting, log


def scripted_clock(start: datetime = SCRIPTED_START) -> Callable[[], str]:
    """A clock for the scripted run: each call is one minute after the last, so its log is the same everywhere."""
    ticks = iter(range(10_000))
    return lambda: (start + timedelta(minutes=next(ticks))).isoformat()


def ask_person(message: dict, text: str, problems: list[str]) -> dict:
    """Show a draft and its problems at the keyboard, and return the decision that you type."""
    print(f"\n{message['id']} from {GUESTS[message['guest']]['first']}: {message['text']}\nDraft: {text}")
    print(f"Checks: {problems or 'all passed'}")
    by = input("Your name or role: ").strip()
    choice = input("Approve, edit or reject? [a/e/r] ").strip().lower()
    action = {"a": "approve", "e": "edit", "r": "reject"}.get(choice)
    if action == "edit":
        return {"by": by, "action": action, "text": input("The reply to send, on one line: ")}
    if action == "reject":
        return {"by": by, "action": action, "reason": input("Why? ")}
    return {"by": by, "action": action or "unknown"}


def main() -> None:
    live, ask = "--live" in sys.argv[1:], "--ask" in sys.argv[1:] or "--live" in sys.argv[1:]
    draft = ask_ollama if live else StandInModel(GUEST_REPLY_DRAFTS)
    decide = ask_person if ask else (lambda message, text, problems: SCRIPTED_DECISIONS[message["id"]])
    clock = (lambda: datetime.now(UTC).isoformat(timespec="seconds")) if ask else scripted_clock()
    print(f"Drafts from: {MODEL_NAME + ' through Ollama' if live else 'the stand-in model (hand-written drafts)'}")
    print(f"Decisions from: {'you, at the keyboard' if ask else 'the scripted reviewer (written in advance)'}")
    try:
        outbox, waiting, log = run_queue(MESSAGES, draft, decide, clock)
    except urllib.error.URLError:
        sys.exit(f"Ollama does not answer on {OLLAMA_URL}. In the course folder, run `npm run local-model`.")
    except ValueError as problem:
        sys.exit(f"That decision cannot be applied: {problem}.")

    print("\nThe audit log:")
    for entry in log:
        detail = entry.get("outcome") or "checked"
        print(f"  {entry['seq']:>2} {entry['at']} {entry['message']} {entry['by']}: {entry['action']} -> {detail}")
        if entry["problems"]:
            print(f"       problems: {entry['problems']}")
        if entry.get("reason"):
            print(f"       reason: {entry['reason']}")
    drafts_failing = sum(1 for entry in log if entry["action"] == "drafted" and entry["problems"])
    print(f"\n{drafts_failing} of {len(MESSAGES)} drafts failed at least one check.")
    rejected = sum(1 for entry in log if entry.get("outcome") == "rejected")
    print(f"Sent: {len(outbox)}. Rejected by a person: {rejected}. Waiting, blocked by a check: {len(waiting)}.")
    print(f"The log checks out: {verify_log(log) is None}.")

    tampered = copy.deepcopy(log)
    tampered[3]["by"] = "Someone else"
    print(f"With entry 4's name changed afterwards, the first entry that fails is: {verify_log(tampered)}.")


if __name__ == "__main__":
    main()
