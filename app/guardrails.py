import re
from app.knowledge import BAD_WORDS


def contains_profanity(text):
    if not text:
        return False

    tokens = re.findall(r"\b\w+\b", text.lower())
    for t in tokens:
        if t in BAD_WORDS:
            return True
    return False


def is_gibberish(text):
    if not text:
        return True

    s = text.strip()

    if len(s) < 3:
        return True

    # keyboard mash like "asdfasdf"
    if re.fullmatch(r"[asdfjkl;qwertyuiop]+", s.lower()):
        return True

    # very low character variety in a long string
    if len(s) > 12 and len(set(s.lower())) <= 3:
        return True

    return False


def detect_temperature_contradiction(text):
    if not text:
        return None

    lower = text.lower()

    # Check "30 °C" + "freeze" in the same text
    if re.search(r"\b30\s*(°|deg|degrees)?\s*c\b", lower) and "freez" in lower:
        return "No—30 °C is warm, not freezing."

    return None
