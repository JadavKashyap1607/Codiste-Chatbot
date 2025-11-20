from typing import Dict, Set, List

# Knowledge base question and answer
MINI_FACTS: Dict[str, str] = {
    "capital of australia": "Canberra",
    "capital of india": "New Delhi",
    "capital of france": "Paris",
    "largest planet": "Jupiter",
    "h2o formula": "H2O",
    "first element": "Hydrogen",
    "speed of light": "299,792,458 m/s",
    "pi approx": "3.14159",
    "moon landing year": "1969",
    "largest ocean": "Pacific Ocean",
    "tallest mountain": "Mount Everest",
    "human body temp": "around 37 °C",
    "water freezes c": "0 °C",
    "water boils c": "100 °C",
    "python creator": "Guido van Rossum",
    "http port": "80",
    "https port": "443",
    "cpu stands for": "central processing unit",
    "ram stands for": "random access memory",
    "longest river": "The Nile",
}

# Profanity Keywords
BAD_WORDS: Set[str] = {
    "idiot", "stupid", "dumb", "shit", "fuck", "asshole", "moron"
}

# Weekday List
DAYS: List[str] = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
