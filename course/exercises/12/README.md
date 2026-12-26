# Business drafts with a person approving

## Concept

Harbour View Hotel's front desk answers dozens of guest messages a day, and a small model can draft every reply in seconds. Sending those drafts straight to guests would be quick, and some of them would be a disaster: a reply that tells one guest another guest's name and room, an invoice copied to the wrong address, a curt answer to an angry guest, or a refund that nobody was allowed to offer. A draft can read perfectly well and still be one of these.

So the hotel uses a **draft-then-approve** workflow. The model drafts; checks in code run on every draft; and a **person in the loop**, someone at the front desk, decides each one: **approve** it as it is, **edit** it and send the edited text, or **reject** it with a reason. Nothing goes to a guest without a person's decision, and a person cannot approve a draft that fails a check. Every step goes into an **audit log**, a record in order of who did what and when, built so that a later change to it shows. This lesson builds all of it.

## Theory

**Give the model only what it needs.** `build_prompt` gives the model the guest's first name and the message, and nothing else: not the surname, the room, the email address or any other guest's details. A model cannot leak what it was never given. This is **data minimisation**: use only the personal data that a task needs. It lowers the risk; it does not remove it, because a draft can still pick up details from elsewhere, such as an earlier message in a mixed-up thread, which is why the checks exist.

**The checks before sending.** `pre_send_checks(text, guest_id, guests)` returns the list of checks that a draft fails, and an empty list means it may go out:

- **Length:** fewer than 15 words does not answer the guest, and more than 120 is not the short reply that a front desk sends (`MIN_WORDS` and `MAX_WORDS`, choices).
- **The guest's name:** a reply that never uses the guest's first name is likely a reply to someone else, or no one.
- **Another guest:** any other guest's first name or surname, as a whole word. The check reports the guest's **id**, such as `G1`, not the name, so that the check's own result, which goes in the log, carries nobody's name.
- **Another room:** "room 214" when the guest is not in room 214.
- **Contact details:** any email address that is not the guest's own, and any run of 7 or more digits, as a phone number has. The hotel's own contact details belong in a fixed signature, not in a draft.
- **Tone:** phrases that read as blunt or blaming (`BLUNT_PHRASES`: "as I said", "calm down" and others, a choice of this hotel), and **shouting**, a word of 3 or more capital letters and no small ones (`SHOUT_LETTERS`), such as "NOT".

These checks catch patterns. They cannot catch meaning: a polite, well-formed draft that promises a full refund passes every one. That is what the person is for.

**The person's decision.** `apply_decision` takes a decision, `{"by": ..., "action": ..., "text" or "reason": ...}`, and applies it:

- **approve** sends the draft, and **edit** sends the person's text, but only if that text passes the checks. Otherwise the outcome is **blocked**, and the message waits in the queue for another decision. The checks are a gate for people too: a person in a hurry cannot approve a phone number into a reply.
- **reject** sends nothing, and needs a reason, so that the next person knows what to do.
- Every decision needs the name or role of the person who made it, `by`. A decision that nobody owns cannot be checked later.

**An audit log that shows changes.** `add_entry` appends an entry to the log with three more fields: `seq`, its number in the log; `prev`, the fingerprint of the entry before it; and `hash`, its own fingerprint. A **fingerprint**, or **hash**, here SHA-256 from Python's [hashlib](https://docs.python.org/3/library/hashlib.html), is a short code worked out from the whole entry: change one letter of the entry and the fingerprint is completely different, and there is no practical way to make a different entry with the same fingerprint. Because each entry carries the fingerprint of the one before, the entries form a **hash chain**. `verify_log` walks the chain and returns the number of the first entry that does not check out: one that was changed or moved, or the one after an entry removed from the middle. It cannot see entries cut off the end, because what is left is still a valid chain; to catch that, keep the latest fingerprint, or the number of entries, somewhere else as well. A chain shows a change; it does not stop one. In production the log is also kept where the people it records cannot edit it.

**What the log keeps.** Each decision's entry keeps the fingerprint of the reply that was sent, `sent_sha256`, not the reply itself. The outbox holds the reply; the log proves which reply it was, without a second copy of a guest's personal message.

**Three ways to run this lesson.** Read this before you run anything:

- **The tests, and `python main.py`, use no model and no person.** The drafts come from the course's **stand-in model**: hand-written drafts in `course_support/stand_in.py`, one per message, not a recording of any model. They are written with the faults that drafts really have, so that every check has something to catch. The decisions come from a **scripted reviewer**, `SCRIPTED_DECISIONS` in `main.py`: decisions written in advance, standing in for a person. Both are the same every time, so the numbers in this lesson are the same for everyone.
- **`python main.py --ask`** keeps the hand-written drafts and asks you to decide each one at the keyboard.
- **`python main.py --live`** has the real model, `qwen2.5:0.5b`, draft the replies through Ollama on your own computer, and always asks you to decide. Its drafts and numbers are yours; this lesson quotes none of them.

## Check questions

```question
id: checks-or-person
prompt: A draft to a guest whose dinner was cold is polite, uses her name and passes every check. It promises a full refund of her stay, which only the general manager may offer. What stops it?
options:
  - The tone check
  - "Nothing in the code: the person reviewing it, who rejects it with a reason"
  - The length check
answer: "Nothing in the code: the person reviewing it, who rejects it with a reason"
explanation: >-
  The checks catch patterns, such as a phone number or a blunt phrase. A promise that nobody may make is a matter of
  meaning and of the hotel's rules, and only a person who knows them catches it. In the scripted run, this is M5.
```

```question
id: cannot-approve-past
prompt: A receptionist approves a draft without reading it, and the draft carries another guest's email address. What happens?
options:
  - It is sent, because a person approved it
  - It is blocked by the checks, logged, and stays in the queue for another decision
  - The receptionist's account is locked
answer: It is blocked by the checks, logged, and stays in the queue for another decision
explanation: >-
  A person decides, and the checks still apply to what they decide. In the scripted run, M3 is approved without
  being read, and the log records it as blocked.
```

```question
id: id-not-name
prompt: Why does the check report "names another guest (G1)" and not the guest's name?
options:
  - Because ids are shorter
  - Because the check's result goes into the audit log, and a log that copied the name would spread the very personal data that the check exists to stop
  - Because the model does not know the name
answer: Because the check's result goes into the audit log, and a log that copied the name would spread the very personal data that the check exists to stop
explanation: >-
  A log is kept for a long time and read by more people than the guest's message. The id is enough for someone
  authorised to look the guest up. A test checks that no guest's first name or surname appears anywhere in the log.
```

```question
id: hash-chain
prompt: In your own words, what does the hash chain of the audit log prove, and what does it not?
answer: It proves that the log is as it was written. If an entry is changed or moved, or one is removed from the middle, its fingerprint or the next entry's link no longer matches, and verify_log names the first entry that fails. Entries cut off the end are not seen; catching that needs the latest fingerprint or the entry count kept elsewhere. It does not stop someone changing the log, or rewriting every fingerprint after a change; that needs the log kept where the people it records cannot edit it.
explanation: >-
  In the run, changing the name on entry 4 makes verify_log return 4. Detection and protection are different jobs,
  and an audit needs both.
```

## Hands-on

`main.py` gives you `ask_ollama`, `build_prompt`, `entry_hash`, `run_queue`, the scripted reviewer and the settings, each named and explained, and imports the invented guests and messages from `course_support/front_desk.py`. Write four functions, and read `test_main.py` first, because the tests are the specification:

- `pre_send_checks(text, guest_id, guests)`: the checks above, with the messages and order in the docstring. `re.search(rf"\b{re.escape(name)}\b", text.lower())` finds a name as a whole word; `re.findall(r"\broom (\d+)", text.lower())` finds the room numbers; `re.findall(EMAIL, text)` finds the email addresses.
- `apply_decision(draft, decision, guest_id, guests)`: approve, edit or reject, with the errors in the docstring.
- `add_entry(log, fields)`: a copy of `fields` with `seq` and `prev`, then `hash` from `entry_hash`, appended to `log`.
- `verify_log(log)`: walk the log and return the `seq` of the first entry whose `seq`, `prev` or `hash` is wrong, or `None`.

Press **Run tests**, and use **Compare** when you are stuck.

**Then run it with the stand-ins.** In a second terminal, from the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/12
python main.py
```

The first two lines say that the drafts are hand-written and the decisions scripted. The log has 12 entries, two per message. M1's draft passes and is approved and sent. M2's names another guest (G1) and gives her room number (214); the duty manager edits it and the edited reply is sent. M3's names another guest (G4) and carries an email address that is not the guest's; the receptionist approves it without reading, and it is blocked. M4's fails three checks, two blunt phrases and shouting, and is rejected with a reason. M5's passes every check, and is rejected because only the general manager may offer a refund. M6's is too long and does not use the guest's name; it is edited and sent. In all, 4 of 6 drafts fail at least one check; 3 replies are sent, 2 are rejected by a person and 1 waits, blocked by a check. The log checks out, and with entry 4's name changed afterwards, `verify_log` returns 4.

**Then decide yourself.** Run `python main.py --ask`, and decide each draft at the keyboard. Try approving M2's draft as it is, and see it blocked. **Then try the real model (optional).** After `npm run local-model` in the `course` folder, run `python main.py --live`. Count, from the log, how many of the model's drafts fail a check, and which checks fail most.

**Experiment:** add `"unfortunately"` to `BLUNT_PHRASES`. None of the hand-written drafts uses it, so `python main.py` gives the same numbers; run `--live` and see whether the model's drafts do. Every phrase you add is a decision about the hotel's voice, and a test should record it.

## Recap and next

You built a draft-then-approve workflow: a prompt with only the data it needs, checks on every draft, a person who approves, edits or rejects, a gate that holds for people too, and an audit log whose hash chain shows any change. **Next:** the Module 1 recap goes back over what steps 1.1 to 1.3 solved, and what changes in production.
