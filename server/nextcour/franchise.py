"""Works out which shows belong to the same series.

This keeps us from recommending season 3 of a new show, and from counting
a series with nine entries nine times. It works from titles alone, so it is
a good guess and not a guarantee.
"""

import re

SEASON_WORDS = re.compile(
    r"\b(\d+(st|nd|rd|th) season|season \d+|part \d+|cour \d+|"
    r"(the )?final season|movie|ova|ona|special|specials)\b"
)
ENDING_NUMBER = re.compile(r"\s+(\d{1,2}|i|ii|iii|iv|v|vi)$")
# A subtitle usually follows one of these marks and a space.
SUBTITLE_MARK = re.compile(r"[:.!?] ")
# Skips short starts, so "Dr. Stone" doesn't become "Dr".
SHORTEST_NAME = 4
# "High School DxD New" belongs with "High School DxD". Shorter names are
# too likely to match by accident.
SHORTEST_SHARED_START = 3


def without_subtitle(title):
    for mark in SUBTITLE_MARK.finditer(title):
        if mark.start() >= SHORTEST_NAME:
            return title[0:mark.start()]
    return title


def franchise_key(title):
    key = without_subtitle(title.lower())
    key = SEASON_WORDS.sub(" ", key)
    key = re.sub(r"[^\w\s]", " ", key)
    key = " ".join(key.split())
    key = ENDING_NUMBER.sub("", key)
    if key == "":
        return title.lower()
    return key


def starts_with_name(key, name):
    if len(name.split()) < SHORTEST_SHARED_START:
        return False
    return key.startswith(name + " ")


def same_franchise(first_key, second_key):
    if first_key == second_key:
        return True
    if starts_with_name(first_key, second_key):
        return True
    return starts_with_name(second_key, first_key)


def group_by_franchise(shows):
    """Return a list of groups. Each group is a list of related shows."""
    # Shortest names first, so "X" is in place before "X New" arrives.
    ordered = sorted(shows, key=key_length)
    groups = {}
    long_names = []
    for show in ordered:
        key = franchise_key(show.title)
        if key not in groups:
            home = key
            for name in long_names:
                if starts_with_name(key, name):
                    home = name
                    break
            if home not in groups:
                groups[home] = []
                if len(key.split()) >= SHORTEST_SHARED_START:
                    long_names.append(key)
            key = home
        groups[key].append(show)
    return list(groups.values())


def key_length(show):
    return len(franchise_key(show.title))


def first_released(shows):
    first = shows[0]
    for show in shows:
        if show.start_date == "":
            continue
        if first.start_date == "" or show.start_date < first.start_date:
            first = show
    return first


def first_entries(shows):
    """Keep one show per franchise: the one that came out first."""
    entries = []
    for group in group_by_franchise(shows):
        entries.append(first_released(group))
    return entries
