import re
from app.knowledge import DAYS, MINI_FACTS

BOOKING_KEYWORDS = {
    "book", "reserve", "table", "reservation",
    "dinner", "lunch", "booking", "seat",
    "spot", "want a table"
}


def detect_intent(text):
    t = (text or "").lower()

    for k in BOOKING_KEYWORDS:
        if k in t:
            return "BookReservation"

    return "SmallTalk"


def extract_time_candidates(text):
    t = (text or "").lower()
    candidates = []

    if re.search(r"\bthis weekend\b|\bweekend\b", t):
        candidates.append("this Saturday")
        candidates.append("this Sunday")

    for day in DAYS:
        m = re.search(r"\b" + day + r"\b\s*(morning|afternoon|evening)?", t)
        if m:
            part_of_day = m.group(1)
            if part_of_day:
                candidate = day.capitalize() + " " + part_of_day
            else:
                candidate = day.capitalize()

            if candidate not in candidates:
                candidates.append(candidate)

    return candidates


def resolve_choice_from_text(candidates, text):
    if not candidates:
        return None

    lower = (text or "").lower()

    for cand in candidates:
        for token in cand.lower().split():
            if token in lower:
                # remove "this " and keep only the day
                clean = cand.replace("this ", "").split()[0]
                return clean.capitalize()

    return None


def extract_party_size(text):
    if not text:
        return None

    m = re.search(r"\b(\d{1,2})\s*(people|persons|person|guests|pax)?\b", text.lower())
    if m:
        try:
            return int(m.group(1))
        except:
            return None

    return None


def find_fact_answer(text):
    if not text:
        return None

    lower = text.lower()

    for key, val in MINI_FACTS.items():
        words = key.split()

        if key in lower or all(w in lower for w in words):
            return val

    return None
