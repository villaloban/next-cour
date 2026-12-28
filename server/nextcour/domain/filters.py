from nextcour.domain.models import Show
from nextcour.domain.preferences import AnimePreferences

def matches_preferences(
    show: Show,
    preferences: AnimePreferences,
    required: set[str],
    excluded: set[str]
) -> bool:

    # Rating
    if preferences.min_rating is not None:
        if show.mean is None or show.mean < preferences.min_rating:
            return False

    # Episodes
    if preferences.min_episodes is not None:
        if show.episodes <= 0 or show.episodes < preferences.min_episodes:
            return False

    if preferences.max_episodes is not None:
        if show.episodes <= 0 or show.episodes > preferences.max_episodes:
            return False

    # Release year
    if preferences.min_year is not None or preferences.max_year is not None:
        year = extract_year(show.start_date)

        if year is None:
            return False

        if preferences.min_year is not None and year < preferences.min_year:
            return False

        if preferences.max_year is not None and year > preferences.max_year:
            return False

    # Genres
    if required or excluded:
        show_genres = {
            genre.strip().lower()
            for genre in show.genres
        }

        if not required.issubset(show_genres):
            return False

        if not excluded.isdisjoint(show_genres):
            return False

    return True


def filter_candidates(
    shows: list[Show],
    preferences: AnimePreferences
) -> list[Show]:

    required = set(preferences.required_genres)
    excluded = set(preferences.excluded_genres)

    return [
        show for show in shows
        if matches_preferences(
            show,
            preferences,
            required,
            excluded
        )
    ]

def extract_year(start_date: str | None) -> int | None:
    if start_date and len(start_date) >= 4:
        year = start_date[:4]

        if year.isascii() and year.isdigit():
            return int(year)

    return None

