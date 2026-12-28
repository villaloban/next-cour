import pytest

from fakes import FakeClient
from nextcour.data.catalog import Catalog
from nextcour.domain.preferences import AnimePreferences
from nextcour.services.recommendations import RecommendationService


# ----------------------------------------
# Service fixture
# ----------------------------------------

@pytest.fixture
def service():
    client = FakeClient()

    catalog = Catalog(client)
    catalog.refresh_if_due()

    return RecommendationService(client, catalog)


# ----------------------------------------
# Parameterized recommendation fixture
# ----------------------------------------

@pytest.fixture(params=["username", "favorites"])
def get_recommendations(request, service):

    def run(preferences=None):

        if request.param == "username":
            return service.for_username(
                username="testuser",
                hidden_ids=[],
                recent_ids=[],
                mature_allowed=False,
                preferences=preferences
            )

        return service.for_favorites(
            favorite_ids=[1, 2, 4],
            hidden_ids=[],
            recent_ids=[],
            mature_allowed=False,
            preferences=preferences
        )

    return run


# ----------------------------------------
# Default behavior
# ----------------------------------------

def test_no_preferences(get_recommendations):

    results = get_recommendations()

    assert len(results) > 0


def test_empty_preferences(get_recommendations):

    preferences = AnimePreferences()

    results = get_recommendations(preferences)

    assert len(results) > 0


# ----------------------------------------
# Rating constraints
# ----------------------------------------

def test_min_rating(get_recommendations):

    preferences = AnimePreferences(
        min_rating=8.0
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        assert result.show.mean is not None
        assert result.show.mean >= 8.0


# ----------------------------------------
# Episode constraints
# ----------------------------------------

def test_max_episodes(get_recommendations):

    preferences = AnimePreferences(
        max_episodes=12
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        assert 0 < result.show.episodes <= 12


def test_min_episodes(get_recommendations):

    preferences = AnimePreferences(
        min_episodes=12
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        assert result.show.episodes >= 12


def test_episode_range(get_recommendations):

    preferences = AnimePreferences(
        min_episodes=10,
        max_episodes=24
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        assert 10 <= result.show.episodes <= 24


# ----------------------------------------
# Genre constraints
# ----------------------------------------

def test_excluded_genres(get_recommendations):

    preferences = AnimePreferences(
        excluded_genres=["Time Travel"]
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        genres = {
            genre.strip().lower()
            for genre in result.show.genres
        }

        assert "time travel" not in genres


def test_required_genres(get_recommendations):

    preferences = AnimePreferences(
        required_genres=["Drama"]
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        genres = {
            genre.strip().lower()
            for genre in result.show.genres
        }

        assert "drama" in genres


def test_genre_normalization(get_recommendations):

    preferences = AnimePreferences(
        required_genres=["  DrAmA  "]
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        genres = {
            genre.strip().lower()
            for genre in result.show.genres
        }

        assert "drama" in genres


# ----------------------------------------
# Release year constraints
# ----------------------------------------

def test_min_year(get_recommendations):

    preferences = AnimePreferences(
        min_year=2015
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        assert result.show.start_date
        assert int(result.show.start_date[:4]) >= 2015


def test_max_year(get_recommendations):

    preferences = AnimePreferences(
        max_year=2020
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        assert result.show.start_date
        assert int(result.show.start_date[:4]) <= 2020


# ----------------------------------------
# Multiple constraints
# ----------------------------------------

def test_multiple_constraints(get_recommendations):

    preferences = AnimePreferences(
        required_genres=["Drama"],
        min_rating=8.0,
        max_episodes=24,
        min_year=2015
    )

    results = get_recommendations(preferences)

    assert len(results) > 0

    for result in results:
        genres = {
            genre.strip().lower()
            for genre in result.show.genres
        }

        assert "drama" in genres
        assert result.show.mean is not None
        assert result.show.mean >= 8.0
        assert 0 < result.show.episodes <= 24
        assert result.show.start_date
        assert int(result.show.start_date[:4]) >= 2015


# ----------------------------------------
# Impossible constraints
# ----------------------------------------

def test_no_matching_recommendations(get_recommendations):

    preferences = AnimePreferences(
        min_rating=10.0
    )

    results = get_recommendations(preferences)

    assert results == []


def test_impossible_episode_count(get_recommendations):

    preferences = AnimePreferences(
        max_episodes=1
    )

    results = get_recommendations(preferences)

    assert results == []


def test_impossible_release_year(get_recommendations):

    preferences = AnimePreferences(
        min_year=2100
    )

    results = get_recommendations(preferences)

    assert results == []