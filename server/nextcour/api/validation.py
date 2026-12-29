"""Checks everything the outside world sends us before we use it."""

import re

from nextcour.domain.preferences import AnimePreferences
from nextcour.errors import invalid_input

USERNAME = re.compile(r"[A-Za-z0-9_-]{2,16}")
MIN_FAVORITES = 3
MAX_FAVORITES = 20
MAX_HIDDEN = 500
MAX_RECENT = 200
MAX_GENRES = 20
MAX_GENRE_LENGTH = 60
MAX_SEARCH_LENGTH = 60
PAGE_START = re.compile(r"[0-9]{1,4}")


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


def read_page_start(value):
    if PAGE_START.fullmatch(value) is None:
        raise invalid_input("start must be a number from 0 to 9999.")
    return int(value)


def read_mature(value):
    """Must be exactly true or false, so a mistake can't turn it on."""
    if not isinstance(value, bool):
        raise invalid_input("mature must be true or false.")
    return value


def read_mature_text(value):
    if value not in ["0", "1"]:
        raise invalid_input("mature must be 0 or 1.")
    return value == "1"

def read_optional_int(value, name):
    """Reads an optional integer, returning None if the value is None."""

    if value is None:
        return None

    if isinstance(value, bool) or not isinstance(value, int):
        raise invalid_input(
            f"{name} must be an integer."
        )

    return value

def read_optional_rating(value):

    if value is None:
        return None

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise invalid_input(
            "minRating must be a number."
        )

    return value

def read_genre_list(value, name):

    if not isinstance(value, list):
        raise invalid_input(
            f"{name} must be a list."
        )

    if len(value) > MAX_GENRES:
        raise invalid_input(
            f"{name} cannot contain more than {MAX_GENRES} genres."
        )

    for genre in value:

        if not isinstance(genre, str):
            raise invalid_input(
                f"{name} must only contain strings."
            )

        if not genre.strip():
            raise invalid_input(
                f"{name} cannot contain empty genres."
            )

        if len(genre) > MAX_GENRE_LENGTH:
            raise invalid_input(
                f"Genre names cannot exceed {MAX_GENRE_LENGTH} characters."
            )

    return value

PREFERENCE_FIELDS = {
    "requiredGenres",
    "excludedGenres",
    "preferredGenres",
    "minEpisodes",
    "maxEpisodes",
    "minRating",
    "minYear",
    "maxYear",
}

def read_preferences(value):

    # Preferences are optional
    if value is None:
        return None

    # Must be a JSON object
    if not isinstance(value, dict):
        raise invalid_input(
            "preferences must be a JSON object."
        )

    # Reject unsupported fields
    unknown_fields = set(value) - PREFERENCE_FIELDS

    if unknown_fields:
        raise invalid_input(
            f"Unsupported preferences: {sorted(unknown_fields)}"
        )

    # Construct and validate the domain object
    try:
        return AnimePreferences(
            required_genres=read_genre_list(
                value.get("requiredGenres", []),
                "requiredGenres"
            ),

            excluded_genres=read_genre_list(
                value.get("excludedGenres", []),
                "excludedGenres"
            ),

            preferred_genres=read_genre_list(
                value.get("preferredGenres", []),
                "preferredGenres"
            ),

            min_episodes=read_optional_int(
                value.get("minEpisodes"),
                "minEpisodes"
            ),

            max_episodes=read_optional_int(
                value.get("maxEpisodes"),
                "maxEpisodes"
            ),

            min_rating=read_optional_rating(
                value.get("minRating")
            ),

            min_year=read_optional_int(
                value.get("minYear"),
                "minYear"
            ),

            max_year=read_optional_int(
                value.get("maxYear"),
                "maxYear"
            )
        )

    except ValueError as error:
        raise invalid_input(str(error)) from error