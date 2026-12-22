"""Groups sequels together, so we don't recommend season 3 of a new show.

This works from titles alone, so it is a good guess and not a guarantee.
"""

import re

SEASON_WORDS = re.compile(
    r"\b(\d+(st|nd|rd|th) season|season \d+|part \d+|cour \d+|"
    r"(the )?final season|movie|ova|ona|special|specials)\b"
)
ENDING_NUMBER = re.compile(r"\s+(\d{1,2}|ii|iii|iv|v|vi)$")


def franchise_key(title):
    key = title.lower()
    key = key.split(": ")[0]
    key = SEASON_WORDS.sub(" ", key)
    key = re.sub(r"[^\w\s]", " ", key)
    key = " ".join(key.split())
    key = ENDING_NUMBER.sub("", key)
    if key == "":
        return title.lower()
    return key


def first_entries(shows):
    """Keep one show per franchise: the one that came out first."""
    earliest = {}
    for show in shows:
        key = franchise_key(show.title)
        if key not in earliest:
            earliest[key] = show
            continue
        current = earliest[key]
        if show.start_date != "" and show.start_date < current.start_date:
            earliest[key] = show
    return list(earliest.values())
