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


def key_of(show):
    """Work out a show's key once and keep it with the show."""
    if show.series_key is None:
        show.series_key = franchise_key(show.title)
    return show.series_key


def shorter_names(key):
    """Every shorter name this key could belong to, shortest first.

    "high school dxd new" gives ["high school dxd"].
    """
    words = key.split()
    names = []
    for count in range(SHORTEST_SHARED_START, len(words)):
        names.append(" ".join(words[0:count]))
    return names


class KnownSeries:
    """Answers "is this part of a series on the list?" very quickly.

    Comparing every show with every title on a long list takes hundreds of
    thousands of steps. Sets let us look the answer up instead.
    """

    def __init__(self, keys):
        self.names = set(keys)
        self.beginnings = set()
        for key in self.names:
            for name in shorter_names(key):
                self.beginnings.add(name)

    def includes(self, key):
        # The same name, or the list has a longer version of it.
        if key in self.names or key in self.beginnings:
            return True
        # Or the list has a shorter version of it.
        for name in shorter_names(key):
            if name in self.names:
                return True
        return False


def group_by_franchise(shows):
    """Return a list of groups. Each group is a list of related shows."""
    # Shortest names first, so "X" is in place before "X New" arrives.
    ordered = sorted(shows, key=key_length)
    groups = {}
    for show in ordered:
        key = key_of(show)
        if key not in groups:
            for name in shorter_names(key):
                if name in groups:
                    key = name
                    break
        if key not in groups:
            groups[key] = []
        groups[key].append(show)
    return list(groups.values())


def key_length(show):
    return len(key_of(show))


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
