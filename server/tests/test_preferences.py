import pytest

from nextcour.domain.preferences import AnimePreferences


# ----------------------------------------
# Default preferences
# ----------------------------------------

def test_default_preferences():
    preferences = AnimePreferences()

    assert preferences.min_episodes is None
    assert preferences.max_episodes is None
    assert preferences.min_rating is None
    assert preferences.min_year is None
    assert preferences.max_year is None

    assert preferences.required_genres == []
    assert preferences.excluded_genres == []
    assert preferences.preferred_genres == []
    assert preferences.tone == []
    assert preferences.reference_anime == []


def test_independent_preferences():
    user_a = AnimePreferences()
    user_b = AnimePreferences()

    user_a.required_genres.append("action")

    assert user_a.required_genres == ["action"]
    assert user_b.required_genres == []


# ----------------------------------------
# Episode validation
# ----------------------------------------

@pytest.mark.parametrize(
    "min_episodes, max_episodes",
    [
        (12, 24),
        (1, 100),
        (50, 50),
        (None, 24),
        (12, None),
        (None, None),
    ]
)
def test_valid_episode_ranges(min_episodes, max_episodes):
    preferences = AnimePreferences(
        min_episodes=min_episodes,
        max_episodes=max_episodes
    )

    assert preferences.min_episodes == min_episodes
    assert preferences.max_episodes == max_episodes


@pytest.mark.parametrize(
    "min_episodes, max_episodes, expected_error",
    [
        (-5, None, "min_episodes must be at least 1"),
        (None, -10, "max_episodes must be at least 1"),
        (0, 24, "min_episodes must be at least 1"),
        (50, 12, "min_episodes cannot exceed max_episodes"),
        (10, 0, "max_episodes must be at least 1"),
    ]
)
def test_invalid_episode_ranges(
    min_episodes,
    max_episodes,
    expected_error
):
    with pytest.raises(ValueError, match=expected_error):
        AnimePreferences(
            min_episodes=min_episodes,
            max_episodes=max_episodes
        )


# ----------------------------------------
# Rating validation
# ----------------------------------------

@pytest.mark.parametrize(
    "rating",
    [0.0, 0.1, 5.0, 7.5, 9.9, 10.0]
)
def test_valid_ratings(rating):
    preferences = AnimePreferences(min_rating=rating)

    assert preferences.min_rating == rating


@pytest.mark.parametrize(
    "rating",
    [-100.0, -5.0, -1.0, -0.1, 10.1, 11.0, 100.0]
)
def test_invalid_ratings(rating):
    with pytest.raises(
        ValueError,
        match="min_rating must be between 0 and 10"
    ):
        AnimePreferences(min_rating=rating)


# ----------------------------------------
# Release year validation
# ----------------------------------------

@pytest.mark.parametrize(
    "min_year, max_year",
    [
        (2000, 2020),
        (2018, 2018),
        (2015, None),
        (None, 2020),
        (None, None),
    ]
)
def test_valid_year_ranges(min_year, max_year):
    preferences = AnimePreferences(
        min_year=min_year,
        max_year=max_year
    )

    assert preferences.min_year == min_year
    assert preferences.max_year == max_year


@pytest.mark.parametrize(
    "min_year, max_year",
    [
        (2020, 2010),
        (2025, 2024),
        (2015, 1990),
    ]
)
def test_invalid_year_ranges(min_year, max_year):
    with pytest.raises(
        ValueError,
        match="min_year cannot exceed max_year"
    ):
        AnimePreferences(
            min_year=min_year,
            max_year=max_year
        )


# ----------------------------------------
# Genre normalization
# ----------------------------------------

@pytest.mark.parametrize(
    "input_genres, expected_genres",
    [
        (["ACTION"], ["action"]),
        ([" ROMANCE "], ["romance"]),
        (["FaNtAsY"], ["fantasy"]),
        (["  Sci-Fi  "], ["sci-fi"]),
        ([], []),
        ([" ACTION ", "ROMANCE"], ["action", "romance"]),
    ]
)
def test_required_genre_normalization(
    input_genres,
    expected_genres
):
    preferences = AnimePreferences(
        required_genres=input_genres
    )

    assert preferences.required_genres == expected_genres


def test_excluded_genre_normalization():
    preferences = AnimePreferences(
        excluded_genres=[" HORROR ", "Romance", "PSYCHOLOGICAL"]
    )

    assert preferences.excluded_genres == [
        "horror",
        "romance",
        "psychological"
    ]


def test_preferred_genre_normalization():
    preferences = AnimePreferences(
        preferred_genres=[" ACTION ", "Adventure", "FANTASY"]
    )

    assert preferences.preferred_genres == [
        "action",
        "adventure",
        "fantasy"
    ]


# ----------------------------------------
# Conflicting genres
# ----------------------------------------

@pytest.mark.parametrize(
    "required_genres, excluded_genres",
    [
        (["Action"], ["Action"]),
        (["Action"], ["ACTION"]),
        (["Romance"], [" romance "]),
        (["Action", "Romance"], ["ROMANCE"]),
        (["Fantasy", "Comedy"], ["Fantasy", "Comedy"]),
    ]
)
def test_conflicting_genres(required_genres, excluded_genres):
    with pytest.raises(ValueError, match="Conflicting genres"):
        AnimePreferences(
            required_genres=required_genres,
            excluded_genres=excluded_genres
        )


def test_non_conflicting_genres():
    preferences = AnimePreferences(
        required_genres=["Action", "Adventure"],
        excluded_genres=["Romance", "Horror"]
    )

    assert preferences.required_genres == ["action", "adventure"]
    assert preferences.excluded_genres == ["romance", "horror"]