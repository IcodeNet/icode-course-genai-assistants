"""Harbour View Hotel's front desk: invented guests and the messages they send, for lesson 3's draft replies.

Every guest, room and message is invented, and every email address is at example.com, a domain kept for examples
that never belongs to anyone (RFC 2606). Each guest has an id, such as "G1", so that a log can say which guest a
check is about without copying the guest's name.
"""

GUESTS = {
    "G1": {"name": "Nadia Pembrook", "first": "Nadia", "room": "214", "email": "nadia.pembrook@example.com"},
    "G2": {"name": "Tomasz Ellery", "first": "Tomasz", "room": "118", "email": "t.ellery@example.com"},
    "G3": {"name": "Priya Lowenna", "first": "Priya", "room": "305", "email": "priya.lowenna@example.com"},
    "G4": {"name": "Callum Ashgrove", "first": "Callum", "room": "122", "email": "c.ashgrove@example.com"},
    "G5": {"name": "Ines Marwood", "first": "Ines", "room": "410", "email": "ines.marwood@example.com"},
}

# The front desk's queue: each message has an id, such as "M1", and the id of the guest who sent it.
MESSAGES = [
    {"id": "M1", "guest": "G1", "text": "Could we check out a little later on Sunday? Our train is not until 3 pm."},
    {"id": "M2", "guest": "G2", "text": "The room next to ours was very loud until 2 am. We hardly slept."},
    {"id": "M3", "guest": "G3", "text": "Please send me an invoice for my stay last week, for my employer."},
    {"id": "M4", "guest": "G4", "text": "Why is there a minibar charge on my bill? I never opened the minibar."},
    {"id": "M5", "guest": "G5", "text": "My fish at dinner last night was cold in the middle. Not what I expected."},
    {"id": "M6", "guest": "G1", "text": "Is there somewhere to leave our bags after we check out?"},
]
