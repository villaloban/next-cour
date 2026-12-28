import pytest

from nextcour.domain.models import Show
from nextcour.domain.preferences import AnimePreferences
from nextcour.domain.filters import (
    extract_year,
    matches_preferences,
    filter_candidates,
)


# ----------------------------------------
# Fixtures
# ----------------------------------------

@pytest.fixture
def sample_show():
    show = Show(1, "Example Anime", ["Action", "Adventure"])
    show.episodes = 24
    show.mean = 8.5
    show.start_date = "2019-04-06"

    return show


@pytest.fixture
def sample_catalog():
    naruto = Show(1, "Naruto", ["Action", "Adventure"])
    naruto.episodes = 220
    naruto.mean = 8.0
    naruto.start_date = "2002-10-03"

    demon_slayer = Show(2, "Demon Slayer", ["Action", "Fantasy"])
    demon_slayer.episodes = 26
    demon_slayer.mean = 8.5
    demon_slayer.start_date = "2019-04-06"

    death_note = Show(3, "Death Note", ["Mystery", "Supernatural"])
    death_note.episodes = 37
    death_note.mean = 8.6
    death_note.start_date = "2006-10-04"

    toradora = Show(4, "Toradora", ["Romance", "Comedy"])
    toradora.episodes = 25
    toradora.mean = 8.0
    toradora.start_date = "2008-10-02"

    return [naruto, demon_slayer, death_note, toradora]


# ----------------------------------------
# Year extraction
# ----------------------------------------

@pytest.mark.parametrize(
    "start_date, expected",
    [
        ("2019-04-06", 2019),
        ("2020", 2020),
        ("1999-12", 1999),
        ("2005-01-01", 2005),
        ("", None),
        ("Unknown", None),
        ("20", None),
        (None, None),
    ]
)
def test_extract_year(start_date, expected):
    assert extract_year(start_date) == expected


# ----------------------------------------
# Individual preference matching
# ----------------------------------------

@pytest.mark.parametrize(
    "preferences, expected",
    [
        # Default preferences
        (AnimePreferences(), True),

        # Rating
        (AnimePreferences(min_rating=8.5), True),
        (AnimePreferences(min_rating=8.6), False),

        # Episodes
        (AnimePreferences(max_episodes=24), True),
        (AnimePreferences(max_episodes=23), False),
        (AnimePreferences(min_episodes=25), False),
        (AnimePreferences(min_episodes=24), True),

        # Release year
        (AnimePreferences(min_year=2019), True),
        (AnimePreferences(min_year=2020), False),
        (AnimePreferences(max_year=2018), False),
        (AnimePreferences(max_year=2019), True),

        # Required genres
        (
            AnimePreferences(
                required_genres=["Action", "Adventure"]
            ),
            True
        ),
        (
            AnimePreferences(
                required_genres=["Action", "Romance"]
            ),
            False
        ),

        # Excluded genres
        (AnimePreferences(excluded_genres=["Horror"]), True),
        (AnimePreferences(excluded_genres=["Adventure"]), False),

        # Genre normalization
        (AnimePreferences(required_genres=[" ACTION "]), True),

        # Soft preferences should not eliminate shows
        (AnimePreferences(preferred_genres=["Romance"]), True),
        (AnimePreferences(tone=["Dark"]), True),
    ]
)
def test_matches_preferences(sample_show, preferences, expected):

    result = matches_preferences(
        sample_show,
        preferences,
        set(preferences.required_genres),
        set(preferences.excluded_genres)
    )

    assert result is expected


# ----------------------------------------
# Missing anime data
# ----------------------------------------

def test_missing_rating(sample_show):
    sample_show.mean = None

    preferences = AnimePreferences(min_rating=7.0)

    assert not matches_preferences(
        sample_show,
        preferences,
        set(),
        set()
    )


def test_missing_episodes(sample_show):
    sample_show.episodes = 0

    preferences = AnimePreferences(max_episodes=24)

    assert not matches_preferences(
        sample_show,
        preferences,
        set(),
        set()
    )


def test_missing_year(sample_show):
    sample_show.start_date = ""

    preferences = AnimePreferences(min_year=2015)

    assert not matches_preferences(
        sample_show,
        preferences,
        set(),
        set()
    )


def test_missing_data_without_constraints(sample_show):
    sample_show.mean = None
    sample_show.episodes = 0
    sample_show.start_date = ""

    preferences = AnimePreferences()

    assert matches_preferences(
        sample_show,
        preferences,
        set(),
        set()
    )


# ----------------------------------------
# Candidate filtering
# ----------------------------------------

def test_filter_candidates_no_preferences(sample_catalog):
    preferences = AnimePreferences()

    results = filter_candidates(sample_catalog, preferences)

    assert results == sample_catalog


def test_filter_candidates_required_genre(sample_catalog):
    preferences = AnimePreferences(
        required_genres=["Action"]
    )

    results = filter_candidates(sample_catalog, preferences)

    assert [show.id for show in results] == [1, 2]


def test_filter_candidates_excluded_genre(sample_catalog):
    preferences = AnimePreferences(
        excluded_genres=["Romance"]
    )

    results = filter_candidates(sample_catalog, preferences)

    assert [show.id for show in results] == [1, 2, 3]


def test_filter_candidates_multiple_constraints(sample_catalog):
    preferences = AnimePreferences(
        required_genres=["Action"],
        min_rating=8.0,
        max_episodes=50,
        min_year=2015
    )

    results = filter_candidates(sample_catalog, preferences)

    assert [show.id for show in results] == [2]


def test_filter_candidates_no_matches(sample_catalog):
    preferences = AnimePreferences(
        min_rating=10.0
    )

    results = filter_candidates(sample_catalog, preferences)

    assert results == []


def test_filter_candidates_empty_catalog():
    preferences = AnimePreferences(
        required_genres=["Action"]
    )

    results = filter_candidates([], preferences)

    assert results == []


def test_filter_candidates_preserves_original_catalog(sample_catalog):
    original_catalog = sample_catalog.copy()

    preferences = AnimePreferences(
        required_genres=["Romance"]
    )

    results = filter_candidates(sample_catalog, preferences)

    assert results == [original_catalog[3]]
    assert sample_catalog == original_catalog