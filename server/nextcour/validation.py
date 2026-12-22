"""Checks everything the outside world sends us before we use it."""

import re

from nextcour.errors import invalid_input

USERNAME = re.compile(r"[A-Za-z0-9_-]{2,16}")
MIN_FAVORITES = 3
MAX_FAVORITES = 20
MAX_HIDDEN = 500
MAX_SEARCH_LENGTH = 60


def read_id_list(value, name, maximum):
    if not isinstance(value, list) or len(value) > maximum:
        raise invalid_input(name + " must be a list of up to " + str(maximum) + " ids.")
    for item in value:
        # In Python True counts as an int, so rule out booleans too.
        if isinstance(item, bool) or not isinstance(item, int) or item < 1:
            raise invalid_input(name + " must only contain show ids.")
    return value


def read_username(value):
    if not isinstance(value, str) or USERNAME.fullmatch(value) is None:
        raise invalid_input(
            "Usernames are 2 to 16 letters, numbers, dashes or underscores."
        )
    return value


def read_favorites(value):
    ids = read_id_list(value, "favoriteIds", MAX_FAVORITES)
    if len(set(ids)) < MIN_FAVORITES:
        raise invalid_input("Pick at least 3 shows.")
    return ids


def read_body(body):
    if not isinstance(body, dict):
        raise invalid_input("Send a JSON object.")
    if ("username" in body) == ("favoriteIds" in body):
        raise invalid_input("Send either username or favoriteIds.")
    return body


def read_search(value):
    return value.strip()[0:MAX_SEARCH_LENGTH]
